# AlbumPro Downloader Bypass

[![Python Version](https://img.shields.io/badge/python-3.7+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An automated downloader for AlbumPro galleries that bypasses download restrictions, allowing you to download all photos from a password-protected gallery quickly and efficiently.

## 🚀 Features

- ✅ **Automatic Login** - Automatically logs into protected galleries
- ✅ **Bulk Download** - Downloads all gallery photos at once
- ✅ **Parallel Download** - Uses async/await for simultaneous downloads (batch of 10)
- ✅ **Resume Download** - Doesn't re-download existing files
- ✅ **Debug Mode** - Saves HTML files for troubleshooting
- ✅ **Headless Browser** - Runs without graphical interface (optional)
- ✅ **Cross-platform** - Works on Windows, Linux and macOS

## 📋 Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

## 🔧 Installation

1. Clone the repository:
```bash
git clone https://github.com/your-username/alboompro-downloader-bypass.git
cd alboompro-downloader-bypass
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Playwright browsers:
```bash
playwright install chromium
```

## ⚙️ Configuration

Edit the settings in the `main.py` file:

```python
# Configuration
GALLERY_URL = "https://yourdomain.alboompro.com/proof/pt-BR/s/order-x"
EMAIL = "your@email.com"
PASSWORD = "your_password"
OUTPUT_DIR = "downloads_async"
```

### Available Parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `GALLERY_URL` | AlbumPro gallery URL | `https://example.alboompro.com/proof/...` |
| `EMAIL` | Login email | `user@example.com` |
| `PASSWORD` | Gallery password | `mypassword123` |
| `OUTPUT_DIR` | Download destination folder | `downloads` |

## 🎯 How to Use

1. Configure your credentials in `main.py`

2. Run the script:
```bash
python main.py
```

3. Wait for the process:
   - Script will open a headless browser
   - Will log in automatically
   - Will extract photo IDs
   - Will download all images in parallel

### Example Output:
```
Target: https://example.alboompro.com/proof/pt-BR/s/order-123
Launching browser for login.
Navigating to https://example.alboompro.com/...
Login required. Filling credentials.
Waiting for navigation after login.
Collection ID: 12345
Found 25 photo IDs via 'value' list.
Starting download of 25 photos...
Downloaded image_1.jpg
Downloaded image_2.jpg
...
All downloads complete.
```

## 📁 Project Structure

```
alboompro-downloader-bypass/
├── main.py                 # Main script
├── requirements.txt        # Project dependencies
├── README.md              # This file
├── downloads_async/       # Folder where images are saved
├── debug_scan_last.html   # Debug: last scanned HTML
├── debug_review_page.html # Debug: review page
└── debug_no_photos.html   # Debug: when no photos are found
```

## 🛠️ How It Works

1. **Authentication**: Uses Playwright to navigate to the gallery and perform login
2. **Data Extraction**: Analyzes HTML to find photo IDs and collection ID
3. **Download**: Uses AlbumPro's internal API (`/api/public/download`) to download images
4. **Concurrency**: Processes downloads in batches of 10 to optimize speed

## ⚠️ Known Limitations

- Only works for galleries protected by email/password
- May not work if AlbumPro changes its HTML structure
- Requires the gallery to be accessible via the `/review` endpoint

## 🐛 Debugging

If the script doesn't find photos, check the debug files:

- `debug_review_page.html` - Review page HTML
- `debug_scan_last.html` - Last analyzed HTML
- `debug_no_photos.html` - HTML when no photos are found

### Common Issues:

| Problem | Solution |
|---------|----------|
| "No photos found" | Verify the gallery is correct and accessible |
| "Failed to get cookies" | Confirm email/password are correct |
| Timeout errors | Increase wait time or check your connection |

## 📝 Important Notes

- **Ethical Use**: This script is for educational purposes and personal backups
- **Respect Rights**: Don't use to download copyrighted content without permission
- **Updates**: AlbumPro may change its API, requiring script updates

## 🔄 Customization

### Change batch size:
```python
BATCH_SIZE = 20  # Increase for faster downloads (more memory usage)
```

### Disable headless mode (see the browser):
```python
browser = await p.chromium.launch(headless=False)
```

### Change filename format:
```python
filename = f"photo_{index:03d}.jpg"  # photo_001.jpg, photo_002.jpg, etc.
```

## 🤝 Contributing

Contributions are welcome! Feel free to:

1. Fork the project
2. Create a branch for your feature (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is under the MIT license. See the [LICENSE](LICENSE) file for more details.

## ⚖️ Disclaimer

This software is provided "as is", without any warranties. Using this script to download content without authorization may violate AlbumPro's terms of service and copyright laws. The user is solely responsible for the use of this tool.

## 📞 Support

- Open an [Issue](https://github.com/your-username/alboompro-downloader-bypass/issues) to report bugs
- For questions, check the debugging section above

## 🙏 Acknowledgments

- Playwright team for excellent browser automation
- AlbumPro (for the technical challenge 😅)

---

⭐ Star this repo if you found it useful!
