# Excel Image Embedder

A Python tool that downloads images from URLs and embeds them as resized thumbnails directly into Excel workbooks. Perfect for creating product catalogs, inventory sheets, or any spreadsheet that benefits from inline images.

## ✨ Features

- **Automatic Image Download**: Fetches images from URLs in your CSV/Excel files
- **Smart Resizing**: Resizes images before embedding (drastically reduces file size)
- **Format Flexibility**: Reads both CSV and Excel (`.xlsx`, `.xls`) files
- **Amazon ASIN Support**: Falls back to Amazon CDN if primary image URL fails
- **Configurable**: Customize image size, column names, and more via CLI flags
- **Efficient**: Outputs a single `.xlsx` file with all data and embedded images

## 📦 Installation

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository**:

   ```bash git clone https://github.com/yourusername/sellercentral-data.git
   cd sellercentral-data
   ```

2. **Create a virtual environment** (recommended):

   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 Usage

### Basic Usage

```bash
python embed_covers.py --csv your_file.csv --img-col image_url
```

### Full Example

```bash
python embed_covers.py \
  --csv ~/Downloads/products.csv \
  --out ~/Downloads/products_with_images.xlsx \
  --img-col image \
  --size 120 \
  --timeout 10
```

### Command-Line Options

| Flag        | Default                                  | Description                               |
| ----------- | ---------------------------------------- | ----------------------------------------- |
| `--csv`     | `~/Downloads/inventory.csv`              | Path to input CSV or Excel file           |
| `--out`     | `~/Downloads/inventory_with_covers.xlsx` | Path to output Excel file                 |
| `--img-col` | `image`                                  | Column name containing image URLs         |
| `--size`    | `90`                                     | Thumbnail size in pixels (width & height) |
| `--timeout` | `15`                                     | HTTP timeout per image (seconds)          |
| `--limit`   | `0`                                      | Process only first N rows (0 = all)       |

## 📄 Input Format

Your CSV/Excel file should have a column with image URLs:

```csv
title,image,price
"Product A",https://example.com/image1.jpg,29.99
"Product B",https://example.com/image2.jpg,39.99
```

The script will:

1. Read all columns from your input file
2. Download images from the specified column
3. Resize them to your specified dimensions
4. Create a new Excel file with all original data + a new "Cover" column with embedded images

## 🎯 Use Cases

- **E-commerce**: Product catalogs with images
- **Inventory Management**: Visual stock lists
- **Book Collections**: Library catalogs with cover art
- **Real Estate**: Property listings with photos
- **Amazon Sellers**: Product research with thumbnails

## 🛠️ Bonus: Browser Scraper

Included is `scrape_seller_central.js`, a browser console script for scraping data from Amazon Seller Central.

**Usage**:

1. Log into Amazon Seller Central
2. Navigate to your inventory page
3. Open browser console (F12)
4. Paste and run the script
5. Downloads a CSV with product data and image URLs

**Note**: Use responsibly and in accordance with Amazon's Terms of Service.

## 📊 Example Output

**Before** (CSV with URLs):

```
title,price,image_url
Book Title,$19.99,https://...
```

**After** (Excel with embedded images):

- All original columns preserved
- New "Cover 90x90" column with actual embedded images
- Images persist when sharing the file
- Reasonable file size (thanks to resizing)

## 🔧 Technical Details

- **Image Processing**: Uses Pillow (PIL) for resizing with LANCZOS resampling
- **Excel Generation**: Uses XlsxWriter for creating .xlsx files with embedded images
- **Data Reading**: Uses pandas for CSV/Excel parsing
- **HTTP Requests**: Uses requests library with custom User-Agent headers

## 📝 Tips

- **File Size**: Smaller `--size` values = smaller output files (90px is usually sufficient for thumbnails)
- **Performance**: Use `--limit` to test on a small subset first
- **Column Names**: The script handles case-insensitive column matching
- **ASIN Fallback**: If your data has an "ASIN" column, the script automatically tries Amazon CDN URLs as backup

## 🐛 Troubleshooting

**"Module not found" error**:

```bash
pip install -r requirements.txt
```

**"Permission denied" on output file**:

- Close the output Excel file if it's open
- Check write permissions on the output directory

**Images not downloading**:

- Verify URLs are accessible
- Increase `--timeout` value
- Check your internet connection

## 🤝 Contributing

Contributions are welcome! Feel free to:

- Report bugs
- Suggest features
- Submit pull requests

## 📜 License

MIT License - feel free to use this in your projects!

## ⚠️ Disclaimer

This tool downloads images from public URLs. Ensure you have the right to use and embed any images you process. Respect copyright and terms of service.

---

**Made with ❤️ for spreadsheet enthusiasts**
