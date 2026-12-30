<?php
require __DIR__ . '/vendor/autoload.php';
foreach (array_slice($argv, 1) as $file) {
    try {
        $engine = new Seboettg\CiteProc\CiteProc(file_get_contents($file));
        $result = [];
        foreach (['citation', 'bibliography'] as $mode) {
            $data = json_decode(file_get_contents('data/refs.json'));
            $result[] = trim(html_entity_decode(strip_tags($engine->render($data, $mode))));
        }
        $result[] = '';
    } catch (Throwable $e) {
        $result = ['', '', $e->getMessage()];
    }
    echo json_encode($result) . PHP_EOL;
}
