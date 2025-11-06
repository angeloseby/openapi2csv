#!/usr/bin/env python3

import os
import json
import sys
import csv

def parse_local_docs(file_list_path):
    """
    Parses a list of local OpenAPI/Swagger JSON files and extracts
    title, path, operation, summary, and tags into a CSV.
    """
    
    # This list will hold all our data rows
    all_rows = []
    
    # Define the header row for our CSV
    header = ["source_file", "api_title", "path", "operation", "summary", "tags"]
    all_rows.append(header)

    # A standard list of HTTP operations to check against
    OPERATIONS_TO_CHECK = ['get', 'post', 'put', 'delete', 'options', 'head', 'patch', 'trace']

    try:
        with open(file_list_path, 'r') as f:
            filepaths = f.read().splitlines()
    except FileNotFoundError:
        print(f"Error: Input file not found at {file_list_path}")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading input file: {e}")
        sys.exit(1)

    # Process each file path from the input list
    for filepath in filepaths:
        if not filepath:  # Skip empty lines
            continue

        try:
            source_file = os.path.basename(filepath)
            
            # Use utf-8 encoding for broader compatibility
            with open(filepath, 'r', encoding='utf-8') as f:
                apidocs = json.load(f)

            # 1. Extract object -> info -> title
            # Use .get() to safely access keys that might not exist
            api_title = apidocs.get('info', {}).get('title', 'N/A')

            # 2. Extract object -> paths
            paths = apidocs.get('paths', {})
            if not paths:
                print(f"Warning: No 'paths' found in {source_file}. Skipping.")
                continue

            # Iterate through each path (e.g., "/users", "/pets/{id}")
            for path_name, path_details in paths.items():
                if not isinstance(path_details, dict):
                    continue # Skip invalid path entries

                # Iterate through each operation (get, post, etc.)
                for operation_name in OPERATIONS_TO_CHECK:
                    if operation_name in path_details:
                        operation_details = path_details[operation_name]

                        # Extract summary
                        summary = operation_details.get('summary', '')

                        # Extract tags (which is a list)
                        tags_list = operation_details.get('tags', [])
                        # Format the list as a single string, separated by " | "
                        tags_str = " | ".join(tags_list)

                        # Add all extracted data as a new row
                        all_rows.append([
                            source_file,
                            api_title,
                            path_name,
                            operation_name.upper(), # "GET", "POST", etc.
                            summary,
                            tags_str
                        ])

        except FileNotFoundError:
            print(f"Warning: File not found: {filepath}. Skipping.")
        except json.JSONDecodeError:
            print(f"Warning: Not valid JSON: {filepath}. Skipping.")
        except UnicodeDecodeError:
            print(f"Warning: Encoding error in {filepath}. Try saving it as UTF-8. Skipping.")
        except Exception as e:
            print(f"Warning: Error processing {filepath}: {e}. Skipping.")

    # --- Write to CSV *after* all files are processed ---
    output_filename = 'api_details.csv'
    try:
        # Use the 'csv' module to correctly handle quotes and commas
        with open(output_filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(all_rows)
        
        print(f"Successfully extracted details to {output_filename}")
        print(f"Total rows written: {len(all_rows) - 1}") # -1 for the header

    except Exception as e:
        print(f"Error writing to {output_filename}: {e}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} [file_containing_paths]")
        print(f"Example: python3 {sys.argv[0]} my_api_list.txt")
        sys.exit(1)

    parse_local_docs(sys.argv[1])