#!/bin/bash
# Run this after filling in your Bot App ID
# Creates teams-app.zip ready to upload to Teams

echo "Enter your Bot App ID from dev.botframework.com:"
read -p "App ID: " APP_ID

sed -i "s/YOUR_BOT_APP_ID_HERE/$APP_ID/g" manifest.json
echo "Updated manifest.json"

zip teams-app.zip manifest.json color.png outline.png
echo ""
echo "Done! teams-app.zip is ready."
echo ""
echo "In Microsoft Teams:"
echo "  1. Click Apps → Manage your apps"
echo "  2. Upload an app → Upload a custom app"
echo "  3. Select teams-app.zip"
