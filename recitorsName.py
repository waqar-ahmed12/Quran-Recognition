import requests
from bs4 import BeautifulSoup

def get_everyayah_filenames():
    url = "https://www.everyayah.com/data/"
    
    try:
        # Send a request to the page
        response = requests.get(url)
        response.raise_for_status()
        
        # Parse the HTML content
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # All files and folders are within <a> tags
        links = soup.find_all('a')
        
        print(f"{'Name':<50} | {'Type'}")
        print("-" * 65)
        
        names = []
        for link in links:
            name = link.get('text') or link.get_text()
            
            # Skip the 'Parent Directory' and any breadcrumb links
            if "Parent Directory" in name or name == "../" or name == "/":
                continue
                
            # Identify if it's a folder (ends with /) or a file
            item_type = "Folder" if name.endswith('/') else "File"
            clean_name = name.rstrip('/')
            
            print(f"{clean_name:<50} | {item_type}")
            names.append(clean_name)
            
        return names

    except requests.exceptions.RequestException as e:
        print(f"Error fetching the URL: {e}")
        return []

# Run the function
all_names = get_everyayah_filenames()