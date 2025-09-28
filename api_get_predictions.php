<?php
// api_get_predictions.php
// Acts as a bridge: accepts POST with record(s), forwards to Python inference service,
// stores request and response metadata into DB.

header("Content-Type: application/json");

require_once "db.php";

function http_post_json($url, $data, $timeout = 10) {
    $ch = curl_init($url);
    $payload = json_encode($data);
    curl_setopt($ch, CURLOPT_POSTFIELDS, $payload);
    curl_setopt($ch, CURLOPT_HTTPHEADER, ['Content-Type:application/json']);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_TIMEOUT, $timeout);
    $result = curl_exec($ch);
    $err = curl_error($ch);
    curl_close($ch);
    if ($err) {
        throw new Exception("cURL Error: " . $err);
    }
    return json_decode($result, true);
}

try {
    $input = json_decode(file_get_contents("php://input"), true);
    if (!$input) {
        http_response_code(400);
        echo json_encode(["error" => "Invalid JSON payload"]);
        exit;
    }
    // Basic validation (expect array or object)
    $records = is_array($input) ? $input : [$input];

    // Persist request metadata
    $db = new Database();
    $request_id_sql = "INSERT INTO prediction_requests (payload, created_at) VALUES (:payload, NOW())";
    $db->execute($request_id_sql, [":payload" => json_encode($records)]);
    $request_id = $db->lastInsertId();

    // Call Python inference service
    $inference_url = "http://127.0.0.1:5000/predict";
    $response = http_post_json($inference_url, $records, 20);

    // Store response
    $insert_sql = "INSERT INTO prediction_responses (request_id, response, created_at) VALUES (:request_id, :response, NOW())";
    $db->execute($insert_sql, [":request_id" => $request_id, ":response" => json_encode($response)]);

    // Format and return
    echo json_encode([
        "request_id" => $request_id,
        "prediction" => $response,
        "status" => "ok"
    ]);
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(["error" => $e->getMessage()]);
}
?>
