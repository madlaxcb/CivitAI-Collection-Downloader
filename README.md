# CivitAI Collection Downloader（[中文版说明](https://github.com/madlaxcb/CivitAI-Collection-Downloader/blob/main/README_CN.md)）

A powerful, user-friendly tool to download collections, posts, and user content from CivitAI. This tool supports downloading both images and videos, with smart filtering and metadata preservation.

The original project is a Python tool designed to download media (images and videos) and metadata from CivitAI collections and posts.

This tool came into existence after extensive debugging and "learning experiences." I provide it as-is, with no guarantees, maintenance, or commitments. If CivitAI breaks it tomorrow, I won't be offering any assistance. That said, it works well on my system and has successfully downloaded thousands of images and a few videos.

Most of the original code was generated using Claude Sonnet 3.7.

This is a modified version based on the original CivitAI Downloader. It builds upon the original project's GUI and adds some new features. This version was developed using TRAE and Gemini 3 pro,This version is more of a Collection manager than a downloader. It should be the final version, as I don't have any further needs or features in mind..

https://civitai.com/articles/24054 
You can provide feedback by replying to this post.

## Features

- **Multi-threaded Model Download**: Model files are downloaded using multiple concurrent HTTP Range connections (configurable 1-8 threads) for faster speeds. Falls back to single-thread automatically if the server does not support Range requests.
- **Resume Capability**: Skips already downloaded files to save time and bandwidth. Model downloads support HTTP Range-based resume after interruption.
- **civitaiarchive.com Mirrors**: Model downloads query civitaiarchive.com for mirrors of the requested file and automatically switch to a mirror that supports HTTP Range (currently the HuggingFace mirrors). This enables multi-threaded and resumable downloads without a CivitAI login, and also works for versions CivitAI refuses to serve. Mirrors hosting a different file name are never used, and CivitAI credentials are not sent to third-party hosts.
- **Disk Space Check**: Verifies free disk space before downloading model files to prevent partial downloads and disk-full errors.
- **Smart Filtering**: Options to download images, videos, or both.
- **Metadata Support**: Saves image metadata and generation info (compatible with Stable Diffusion WebUI).
- **Domain Selection**: Choose between `civitai.com` and `civitai.red` as the download source.
- **Proxy Support**: Full HTTP/SOCKS proxy support with authentication for users in restricted network environments.
- **Language Support**: Bilingual interface (English and Simplified Chinese / 简体中文,with the option to add language files to support more languages).
- **User Friendly UI**: Clean interface with progress tracking, logs, and preview.
- **Optimized Video Handling**:
    - **Correct Video Downloads**: Automatically handles CivitAI CDN parameters to ensure valid MP4 files are downloaded instead of WebP previews.
    - **Efficient Previews**: Uses lightweight WebP previews in the UI to reduce memory usage and prevent crashes.
- **Portable**: Available as a standalone single-file executable, no installation required.
- **Customizable**: Editable language files and configuration.

## What's New in v1.4.7

- **civitaiarchive.com Mirror Support**: Model downloads now look the file up on civitaiarchive.com and switch to a mirror that answers HTTP Range requests with `206 Partial Content`, which enables the multi-threaded downloader and resume without a CivitAI login. Only mirrors hosting the same file name are used (case-insensitive), and the CivitAI API key is never sent to third-party mirror hosts. A new `Use civitaiarchive mirrors (resumable)` checkbox in the model options (default on) disables the behaviour; when no resumable mirror exists the original CivitAI URL is used.
- **Verified**: the HuggingFace mirrors return `206` for single-byte probes and for four concurrent chunk ranges, so paid-access versions such as NIJISIS Krea V.2 (435.9 MB) now download through the mirror instead of failing with an HTML page.

## What's New in v1.4.6

- **Version Subfolders**: A model with several versions now downloads each version into its own subfolder (`<ModelDir>/<VersionName>_v<VersionId>/`) containing that version's model files, `images/` previews and version metadata. Preview images and info files of different versions no longer overwrite each other. The model-level metadata JSON stays in the model root folder.
- **HTML Response Detection (Fixed)**: Fixed model downloads that silently saved an HTML page as model data. When CivitAI answers with a web page instead of the file (login required or paid-access model), the downloader now aborts with a clear message instead of writing 177 KB of HTML, retrying three times and reporting a misleading "Incomplete download" error.
- **Invalid .part Cleanup**: A leftover `.part` file that contains HTML is discarded before resuming, so a failed run no longer poisons every following attempt.

## What's New in v1.4.5

- **Safer Range Downloads**: Model downloads now require a `206 Partial Content` response for each ranged chunk. Servers that ignore Range and return `200 OK`, as well as servers that reject Range with `400 Bad Request`, automatically fall back to the single-threaded downloader to prevent corrupted files.
- **Release Cleanup**: Removed local build, distribution, Python cache, and temporary download artifacts before rebuilding the release. These generated files remain excluded from source control.

## What's New in v1.4.4

- **Model Download Range Fallback**: Fixed model downloads failing with `400 Bad Request` on Cloudflare R2 / S3 pre-signed URLs. When the server rejects Range requests (400), the downloader now automatically falls back to single-threaded download instead of failing.

## What's New in v1.4.3

- **Video CDN 503 Fallback**: When a resized video URL returns `503 Service Unavailable`, the downloader automatically retries using the original video URL instead of repeatedly requesting the unavailable resized URL.

## What's New in v1.4.2

- **Multi-threaded Model Download**: Model files now download using multiple concurrent HTTP Range connections (configurable 1-8 threads, default 4) for significantly faster speeds. Each thread downloads a separate chunk; chunks are merged on completion. Automatically falls back to single-thread if the server does not support Range requests. Resume and disk space checks are preserved.

## What's New in v1.4.1

- **Download Crash Fix (Fixed)**: Fixed `'NoneType' object has no attribute 'lower'` when a media item's `mimeType` is `null` in the API response. Such items are now downloaded gracefully instead of aborting the whole batch.
- **Video Library Packaging (Fixed)**: Fixed `DLL load failed while importing _core` on startup. The Windows build now correctly bundles all `av` (PyAV) submodules, extension modules, and the FFmpeg DLLs from `av.libs`, so video playback/preview works out of the box.

## What's New in v1.4

- **Collection Management (Fixed)**: Replaced broken HTML scraping with the official TRPC API (`collection.getAllUser`) for listing user collections. Previous 403 Forbidden errors are resolved.
- **Collection File Listing (Fixed)**: Fixed `'str' object has no attribute 'get'` error when fetching files in a collection. The `image.getInfinite` endpoint returns superjson devalue-serialized data; added a decoder to properly parse it. Now correctly lists all files (images + videos) with full pagination support.
- **API-Only Architecture**: All features now use official CivitAI APIs (TRPC + REST). Removed the last HTML scraping path (CDN key retrieval) in favor of the REST API.
- **Model Download Resume**: Reinforced HTTP Range-based resume for model files. Handles 416 errors, server non-support for Range, and retains `.part` files for next-run resume. Validates downloaded file size against `Content-Length` / API-provided `sizeKB`.
- **Disk Space Verification**: Checks free disk space (with 5% / 50MB safety margin) before starting and resuming model downloads. Aborts early with a clear error if space is insufficient.
- **Robust Error Handling**: A single corrupt media item no longer aborts an entire collection/post/user download. Errors are logged per-item and the batch continues.
- **SOCKS5 Proxy Support**: Added `PySocks` dependency so SOCKS5 proxies work out of the box.
- **Minor Fixes**: Removed unused `import yaml` that caused startup crash; removed unused `beautifulsoup4` dependency.

## What's New in v1.3.0

- **Domain Selection**: Added the ability to switch between `civitai.com` and `civitai.red` in Settings. The API requests will use the selected domain, while CDN downloads remain on `image.civitai.com`.
- **Settings Tab First**: Moved the Settings tab to the first position for quicker access to configuration.
- **Scrollable Settings**: Fixed mouse wheel scrolling on the Settings page for better usability.
- **Single-File Build**: Now distributed as a single `CivitAI_Downloader.exe` file instead of a folder.

## Installation & Usage

### 1. Installation
1.  **Download**: Get the latest release (`CivitAI_Downloader.exe`) from the Releases page.
2.  **Run**: Double-click `CivitAI_Downloader.exe` to launch the application.
    *   *Note: Since the executable is not code-signed, Windows SmartScreen may show "Windows protected your PC" on first run. Click **"More info"** → **"Run anyway"** to proceed.*

### 2. Configuration
1.  **Domain Selection** (New):
    *   Go to the `Settings` tab.
    *   Select your preferred domain (`civitai.com` or `civitai.red`) from the dropdown.
    *   Click `Save Settings`.

2.  **API Key Setup** (Optional but Recommended):
    *   Go to the `Settings` tab.
    *   Enter your CivitAI API Key. You can generate one at CivitAI Settings -> API Key.
    *   Click `Save Settings`.
    *   *Note: An API Key is required for downloading NSFW content or accessing private collections.*

3.  **Language Settings**:
    *   Go to the `Settings` tab.
    *   Select your preferred language (e.g., `zh_CN` or `en`) from the dropdown menu.
    *   Click `Save Settings`. The interface will update immediately.

4.  **Proxy Setup** (If needed):
    *   Go to the `Settings` tab.
    *   Check `Enable Proxy`.
    *   Select Protocol (`HTTP` or `SOCKS5`).
    *   Enter Host (e.g., `127.0.0.1`) and Port (e.g., `7890`).
    *   Click `Save Settings`.

### 3. Downloading Content
1.  **Select Task Type**:
    *   `Collection`: Download a specific collection (e.g., `https://civitai.com/collections/12345`).
    *   `Post`: Download images/videos from a specific post.
    *   `User`: Download all images posted by a specific user.
    *   `Model`: Download model files, example images, and metadata by model ID or URL (e.g., `https://civitai.com/models/12345`). Supports multi-threaded download and version selection.
2.  **Enter ID**:
    *   For URL `https://civitai.com/collections/12345`, the ID is `12345`.
    *   For URL `https://civitai.com/user/username`, the ID is `username`.
3.  **Start Download**:
    *   Click `Start`.
    *   Monitor progress in the log window.
    *   Files are saved to `Pictures/CivitAI` by default (changeable in Settings).

## Development / Running from Source

If you wish to run the code from source or contribute:

### Prerequisites
- Python 3.9 or higher
- Windows 10/11 (Recommended)

### Setup
1.  Clone this repository or download the source code.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Run the application:
    ```bash
    python main.py
    ```

### Building from Source

The project includes a PyInstaller spec file (`CivitAI_Downloader.spec`) that handles bundling all dependencies, including PyAV's FFmpeg DLLs from `av.libs`.

**On Windows:**
```bash
pip install -r requirements.txt
pip install pyinstaller
pyinstaller CivitAI_Downloader.spec --noconfirm --clean
```

**Cross-compiling on Linux (via Docker + Wine):**
```bash
docker run --rm -w /src -v $(pwd):/src tobix/pywine:3.9 \
  sh -c "wine pip install -r requirements.txt && wine python -m PyInstaller CivitAI_Downloader.spec --noconfirm --clean"
```

### Note on `tkVideoPlayer`
This project uses a patched version of `tkVideoPlayer` to ensure compatibility with newer versions of the `av` library (v15.0.0+). The patched library is included as `tkVideoPlayer.py` in this repository. The `requirements.txt` excludes it to prioritize the local patched version.

## License

MIT License
