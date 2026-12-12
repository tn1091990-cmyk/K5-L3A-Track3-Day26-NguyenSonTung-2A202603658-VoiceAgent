$ErrorActionPreference = 'Stop'
$server = 'F:\AIModel\llama-bin-win-hip-radeon-x64\llama-server.exe'
$model = 'F:\AIModel\Gemma4-E4B\gemma-4-E4B-it-Q8_0.gguf'
foreach ($path in @($server, $model)) {
    if (-not (Test-Path -LiteralPath $path)) { throw "Missing file: $path" }
}
& $server -m $model --host 127.0.0.1 --port 8080 -ngl 99 -c 4096 --reasoning off
