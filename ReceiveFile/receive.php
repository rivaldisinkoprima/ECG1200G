<?php
// Konfigurasi
$uploadDirectory = 'D:\Dokumen Rivaldi\ECG1200G\ReceiveFile'; // Direktori tujuan (pastikan ada dan writable)
$maxFileSize = 10 * 1024 * 1024; // Batas ukuran file: 10MB
$allowedMimeType = 'application/xml'; // Tipe MIME yang diizinkan

// Fungsi untuk menghasilkan nama file unik
function generateUniqueFilename($extension) {
    return 'xml_' . time() . '_' . uniqid() . '.' . $extension;
}

// Periksa apakah request adalah POST
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405); // Method Not Allowed
    echo json_encode(['error' => 'Only POST method is allowed']);
    exit;
}

// Periksa header Content-Type
$contentType = isset($_SERVER['CONTENT_TYPE']) ? $_SERVER['CONTENT_TYPE'] : '';
if ($contentType !== $allowedMimeType) {
    http_response_code(400); // Bad Request
    echo json_encode(['error' => 'Invalid Content-Type, expected application/xml']);
    exit;
}

// Baca data XML dari body request
$xmlData = file_get_contents('php://input');
if ($xmlData === false || empty($xmlData)) {
    http_response_code(400); // Bad Request
    echo json_encode(['error' => 'No data received']);
    exit;
}

// Validasi ukuran data
if (strlen($xmlData) > $maxFileSize) {
    http_response_code(400); // Bad Request
    echo json_encode(['error' => 'File size exceeds limit']);
    exit;
}

// Validasi apakah data adalah XML yang valid
$xml = @simplexml_load_string($xmlData);
if ($xml === false) {
    http_response_code(400); // Bad Request
    echo json_encode(['error' => 'Invalid XML format']);
    exit;
}

// Tentukan nama file dan path tujuan
$filename = generateUniqueFilename('xml');
$targetPath = $uploadDirectory . $filename;

// Simpan file ke direktori
if (file_put_contents($targetPath, $xmlData) === false) {
    http_response_code(500); // Internal Server Error
    echo json_encode(['error' => 'Failed to save file']);
    exit;
}

// Kirim respons sukses
http_response_code(200); // OK
echo json_encode([
    'message' => 'File uploaded successfully',
    'filename' => $filename,
    'path' => $targetPath
]);
?>