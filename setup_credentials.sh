#!/bin/bash
# Helper script to set up credentials

echo "Setting up SAFE LANL credentials..."
echo ""
echo "Please enter your SAFE username:"
read -p "Username: " username
echo ""
echo "Please enter your SAFE password:"
read -s -p "Password: " password
echo ""
echo ""

# Create .env file
cat > .env << ENVFILE
SAFE_USERNAME=$username
SAFE_PASSWORD=$password
OUTPUT_DIR=data
ENVFILE

echo "✓ Credentials saved to .env file"
echo ""
echo "You can now run the scraper with:"
echo "  source venv/bin/activate"
echo "  python scrape.py"
