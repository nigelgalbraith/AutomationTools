# Downloads Utility

The Downloads utility automates the downloading of files from
configured URL lists, with optional archive extraction and
missing-file detection.

## Collecting Download Links

Link Gopher is a Firefox extension that extracts links from
web pages and removes duplicate URLs.

Install Link Gopher from:

https://addons.mozilla.org/en-US/firefox/addon/link-gopher/

1. Open the website containing the required download links.
2. Open Link Gopher.
3. Extract all links or filter links by file extension.
4. Copy the required download URLs.
5. Remove unwanted links and directory listing URLs.

## Suggested Download Sources

- Internet Archive — https://archive.org/
- Wikimedia Commons — https://commons.wikimedia.org/
- GitHub Releases — https://github.com/
- Official Linux distribution repositories and mirrors.

Only download files that you have permission to download.

## Generating Links JSON

1. Collect the required direct download URLs.
2. Save the URLs in:

   settings/downloads/input_links.txt

3. Select Generate Links JSON from the Downloads menu.
4. Configure the generated JSON file under LinksConfigs
   in config/Download.json.

## Downloading Files

1. Select View Missing Files to inspect pending downloads.
2. Select Download Missing Files.
3. Select the required configuration group or All.
4. Confirm the download operation.

## Archive Extraction

Supported archive formats:

- ZIP
- 7z

The extract_extensions setting determines which extracted
payload files are copied to the destination directory.

An empty extract_extensions list copies all extracted files.

## Download Tracking

Each entry in the links JSON file contains a check_files list.

This list is automatically updated after successful download
or extraction and is used to identify missing files during
subsequent executions.

Preserve the generated links JSON files to retain download
tracking information.

## Important Notes

- Download URLs must point directly to downloadable files.
- Remove unwanted or duplicate download links.
- Existing files are checked by filename, not binary contents.
- Missing files are downloaded again.
- Authentication-protected downloads may require additional
  functionality.