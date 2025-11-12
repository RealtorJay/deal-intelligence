#!/bin/bash

# Deployment script for AI Deal Intelligence

echo "🚀 Preparing deployment..."

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "Initializing git repository..."
    git init
fi

# Add all files
echo "📦 Staging files..."
git add .

# Check if there are changes to commit
if git diff --staged --quiet; then
    echo "✅ No changes to commit"
else
    echo "💾 Committing changes..."
    git commit -m "Deploy: AI Deal Intelligence system"
fi

# Check if remote exists
if ! git remote | grep -q origin; then
    echo ""
    echo "⚠️  No GitHub remote found!"
    echo ""
    echo "To deploy, you need to:"
    echo "1. Create a new repository on GitHub"
    echo "2. Run: git remote add origin https://github.com/YOUR_USERNAME/deal-intelligence.git"
    echo "3. Run: git push -u origin main"
    echo ""
    echo "Then follow the instructions in DEPLOYMENT.md"
    exit 0
fi

echo "📤 Pushing to GitHub..."
git push origin main

echo ""
echo "✅ Code pushed to GitHub!"
echo ""
echo "Next steps:"
echo "1. Go to https://render.com"
echo "2. Create a new PostgreSQL database"
echo "3. Create a new Redis instance"
echo "4. Create a new Web Service and connect your GitHub repo"
echo "5. Follow the instructions in DEPLOYMENT.md"
echo ""

