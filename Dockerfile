# Use the official Microsoft Playwright Python image (Jammy based) for pre-installed browser deps
FROM mcr.microsoft.com/playwright/python:v1.41.2-jammy

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HOME=/home/pwuser \
    PATH=/home/pwuser/.local/bin:$PATH

# Standard user for Hugging Face Spaces (UID 1000)
WORKDIR $HOME/app

# Install dependencies as root
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Ensure Playwright chromium is installed
RUN playwright install chromium

# Copy the application code and set ownership
COPY --chown=pwuser:pwuser . .

# Set up local directory for Python to find the modular packages
ENV PYTHONPATH=$PYTHONPATH:$HOME/app

# Switch to the non-root user
USER pwuser

# Hugging Face Spaces expect port 7860
EXPOSE 7860

# Run Streamlit with the correct port and security flags (CORS/XSRF) to prevent 403 Forbidden on HF
CMD ["streamlit", "run", "app.py", "--server.port", "7860", "--server.address", "0.0.0.0", "--server.enableCORS", "false", "--server.enableXsrfProtection", "false"]
