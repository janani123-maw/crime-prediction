<?php
// record_incident.php
// Receives incident details, persists to DB, and triggers blockchain recording via a separate service.

header("Content-Type: application/json");
require_once "db.php";

function post_json($url, $data, $timeout = 15) {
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
    if (!$input || !isset($input['location'])) {
        http_response_code(400);
        echo json_encode(["error" => "Invalid payload - location required"]);
        exit;
    }

    $db = new Database();
    $sql = "INSERT INTO incidents (location, crime_type, timestamp, details, reporter, created_at) VALUES (:location, :crime_type, :timestamp, :details, :reporter, NOW())";
    $params = [
        ":location" => $input['location'],
        ":crime_type" => $input['crime_type'] ?? null,
        ":timestamp" => $input['timestamp'] ?? null,
        ":details" => $input['details'] ?? null,
        ":reporter" => $input['reporter'] ?? null
    ];
    $db->execute($sql, $params);
    $incident_id = $db->lastInsertId();

    // Prepare summary to send to the blockchain recording service (a separate Python endpoint)
    $summary = sprintf("Incident #%s: %s at %s - %s",
        $incident_id,
        $params[':crime_type'] ?? 'unknown',
        $params[':location'],
        substr($params[':details'] ?? '', 0, 200)
    );

    $chain_service_url = "http://127.0.0.1:8000/record"; // hypothetical internal service
    try {
        $chain_resp = post_json($chain_service_url, ["incident_id" => $incident_id, "summary" => $summary]);
        // Persist blockchain tx metadata
        $tx_sql = "INSERT INTO incident_chain_records (incident_id, tx_hash, response_metadata, created_at) VALUES (:incident_id, :tx_hash, :metadata, NOW())";
        $db->execute($tx_sql, [":incident_id" => $incident_id, ":tx_hash" => $chain_resp['tx_hash'] ?? null, ":metadata" => json_encode($chain_resp)]);
    } catch (Exception $e) {
        // Non-fatal: chain posting failed; store error
        $err_sql = "INSERT INTO incident_chain_records (incident_id, tx_hash, response_metadata, created_at) VALUES (:incident_id, NULL, :metadata, NOW())";
        $db->execute($err_sql, [":incident_id" => $incident_id, ":metadata" => json_encode(["error" => $e->getMessage()])]);
        $chain_resp = ["error" => $e->getMessage()];
    }

    echo json_encode([
        "incident_id" => $incident_id,
        "chain_result" => $chain_resp,
        "status" => "recorded"
    ]);
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(["error" => $e->getMessage()]);
}
?>
