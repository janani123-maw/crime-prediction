<?php
// db.php
// PDO-based database connection for project APIs.

class Database {
    private $host = "127.0.0.1";
    private $db   = "crime_dashboard";
    private $user = "dbuser";
    private $pass = "dbpassword";
    private $charset = "utf8mb4";
    public $pdo;
    private $err;

    public function __construct() {
        $dsn = "mysql:host={$this->host};dbname={$this->db};charset={$this->charset}";
        $options = [
            PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES   => false,
        ];
        try {
            $this->pdo = new PDO($dsn, $this->user, $this->pass, $options);
        } catch (PDOException $e) {
            $this->err = $e->getMessage();
            error_log("DB Connection error: " . $this->err);
            throw $e;
        }
    }

    public function fetchAll($sql, $params = []) {
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);
        return $stmt->fetchAll();
    }

    public function fetch($sql, $params = []) {
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);
        return $stmt->fetch();
    }

    public function execute($sql, $params = []) {
        $stmt = $this->pdo->prepare($sql);
        return $stmt->execute($params);
    }

    public function lastInsertId() {
        return $this->pdo->lastInsertId();
    }
}

// Usage:
// require_once 'db.php';
// $db = new Database();
// $rows = $db->fetchAll("SELECT * FROM incidents LIMIT 10");
?>
