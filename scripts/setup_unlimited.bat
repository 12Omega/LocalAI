@echo off
REM Unlimited Resources Training Setup Script (Windows)

echo +------------------------------------------------------------------------------+
echo ¦                                                                              ¦
echo ¦          ?? UNLIMITED RESOURCES TRAINING SETUP ??                            ¦
echo ¦                                                                              ¦
echo +------------------------------------------------------------------------------+
echo.

echo ?? Installing dependencies...
pip install --upgrade pip
pip install -r requirements-unlimited.txt

echo.
echo ?? Creating directory structure...
if not exist "unlimited_resources\models" mkdir unlimited_resources\models
if not exist "unlimited_resources\datasets" mkdir unlimited_resources\datasets
if not exist "unlimited_resources\repos" mkdir unlimited_resources\repos
if not exist "training_data" mkdir training_data
if not exist "models" mkdir models
if not exist "evaluation_results" mkdir evaluation_results
echo    ? Directories created

echo.
echo ?? Downloading best model (DeepSeek-Coder-33B)...
set /p download_model="Download DeepSeek-Coder-33B via Ollama? (y/n): "

if /i "%download_model%"=="y" (
    echo    ?? Pulling deepseek-coder:33b...
    ollama pull deepseek-coder:33b
    echo    ? Model downloaded!
) else (
    echo    Skipping model download
)

echo.
echo ? SETUP COMPLETE!
echo.
echo ?? Next Steps:
echo.
echo 1. Download more resources:
echo    python scripts\download_unlimited_resources.py
echo.
echo 2. Evaluate the model:
echo    python -m src.multilang_ai_improvement.cli evaluate --model deepseek-coder:33b --languages python --max-problems 50
echo.
echo 3. Use the model:
echo    ollama run deepseek-coder:33b
echo.
echo ?? Read: UNLIMITED_RESOURCES_TRAINING.md
echo.
pause
