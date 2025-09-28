<?php
// auth.php
// Minimal authentication utilities: login, logout, token generation.
// Not production-grade; intended to show modular structure for project.

session_start();

function hash_password($password) {
    // Use password_hash in PHP for secure hashing
    return password_hash($password, PASSWORD_DEFAULT);
}

function verify_password($password, $hash) {
    return password_verify($password, $hash);
}

function login_user($db, $username, $password) {
    $sql = "SELECT id, username, password_hash, role FROM users WHERE username = :username LIMIT 1";
    $row = $db->fetch($sql, [":username" => $username]);
    if (!$row) {
        return ["success" => false, "error" => "User not found"];
    }
    if (verify_password($password, $row['password_hash'])) {
        $_SESSION['user'] = ["id" => $row['id'], "username" => $row['username'], "role" => $row['role']];
        // simple token for demonstration
        $token = bin2hex(random_bytes(20));
        $db->execute("INSERT INTO sessions (user_id, token, created_at) VALUES (:uid, :token, NOW())", [":uid" => $row['id'], ":token" => $token]);
        return ["success" => true, "token" => $token, "user" => $_SESSION['user']];
    } else {
        return ["success" => false, "error" => "Invalid credentials"];
    }
}

function require_auth() {
    if (empty($_SESSION['user'])) {
        http_response_code(401);
        echo json_encode(["error" => "Unauthorized"]);
        exit;
    }
}

function logout_user($db, $token = null) {
    if ($token) {
        $db->execute("DELETE FROM sessions WHERE token = :token", [":token" => $token]);
    }
    session_unset();
    session_destroy();
    return ["success" => true];
}

// Example usage
/*
require_once 'db.php';
$db = new Database();
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $data = json_decode(file_get_contents("php://input"), true);
    $res = login_user($db, $data['username'], $data['password']);
    echo json_encode($res);
}
*/
?>
