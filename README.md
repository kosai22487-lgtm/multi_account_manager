# Multi Account Manager

A Desktop application for managing multiple social media accounts (Telegram, WhatsApp, Facebook, Line) on Windows PC.

## Features

- Manage up to 30 accounts simultaneously
- Grid UI with account cards
- Chrome Profile auto-creation
- One-click account opening
- Account add/edit/delete
- Platform icons
- Status tracking (Active/Offline)

## Requirements

- Windows 10/11 (64-bit)
- Python 3.10+
- Google Chrome
- RAM: 8GB+ (for 30 accounts)

## Installation

1. Download ZIP from GitHub
2. Extract to folder
3. Double-click install.bat
4. Double-click run.bat

## Usage

1. Click Add Account
2. Enter account name, platform, phone
3. Click Open on account card
4. Login in browser
5. Close browser when done

## Project Structure

- app.py - PyQt6 Grid UI
- account_manager.py - JSON Account Manager
- browser_manager.py - Chrome Profile Manager
- config.json - Configuration
- accounts.json - Account data
- requirements.txt - Dependencies
- install.bat - Windows auto-install
- run.bat - Windows auto-run
- profiles/ - Chrome profiles
- README.md - This file

## Important Notes

- Chrome profiles stored in profiles/ folder
- Do not delete profiles/ folder
- Backup accounts.json before moving PC
- 30 accounts need 6-15GB RAM

## Troubleshooting

### Python not found
Install Python from python.org (check Add to PATH)

### Chrome not found
Install Google Chrome from google.com/chrome

### Browser not opening
Check config.json for Chrome path
