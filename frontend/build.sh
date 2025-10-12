#!/bin/sh

echo "Installing dependencies..."
npm install

echo "Building application..."
npm run build

echo "Checking if dist directory exists..."
if [ -d "dist" ]; then
    echo "✓ Build successful - dist directory created"
    ls -la dist/
else
    echo "✗ Build failed - dist directory not found"
    exit 1
fi