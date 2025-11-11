from PIL import Image
import numpy as np

def debug_scan_page3():
    """Debug scan to understand the actual content of page 3"""
    
    img = Image.open("question_images/page_3.png")
    gray = img.convert('L')
    img_array = np.array(gray)
    
    print(f"Page 3 dimensions: {img_array.shape}")
    
    # Sample different areas of the page to understand content
    areas_to_check = [
        ("Top area", 0, 300),
        ("Upper middle", 300, 600), 
        ("Middle", 600, 900),
        ("Lower middle", 900, 1200),
        ("Bottom", 1200, 1500)
    ]
    
    for area_name, y_start, y_end in areas_to_check:
        print(f"\n=== {area_name} (y={y_start}-{y_end}) ===")
        
        # Check left margin for dark content
        region = img_array[y_start:y_end, 0:200]  # First 200 pixels from left
        
        # Find lines with significant dark content
        dark_lines = []
        for y in range(0, region.shape[0], 10):  # Every 10th line
            if y < region.shape[0]:
                line = region[y, :]
                dark_pixels = np.sum(line < 128)
                if dark_pixels > 10:  # At least 10 dark pixels
                    actual_y = y_start + y
                    dark_lines.append((actual_y, dark_pixels))
        
        if dark_lines:
            print(f"Found {len(dark_lines)} lines with dark content:")
            for y, dark_count in dark_lines[:3]:  # Show first 3
                print(f"  y={y}: {dark_count} dark pixels")
        else:
            print("No significant dark content found")
    
    # Look for specific patterns in promising areas
    print(f"\n=== Detailed scan for question patterns ===")
    
    # Check areas around y=200-400 and y=800-1200 more carefully
    for search_area in [(150, 450, "Q1 area"), (750, 1050, "Q2 area")]:
        y_start, y_end, area_name = search_area
        print(f"\n{area_name} (y={y_start}-{y_end}):")
        
        region = img_array[y_start:y_end, 0:300]
        
        # Find the darkest lines (most likely to contain text)
        line_darkness = []
        for y in range(region.shape[0]):
            line = region[y, :]
            dark_pixels = np.sum(line < 100)  # Very dark threshold
            if dark_pixels > 5:
                line_darkness.append((y_start + y, dark_pixels))
        
        # Sort by darkness and show top candidates
        line_darkness.sort(key=lambda x: x[1], reverse=True)
        
        if line_darkness:
            print(f"Top dark lines (potential question numbers):")
            for y, darkness in line_darkness[:5]:
                print(f"  y={y}: {darkness} very dark pixels")
        else:
            print("No dark lines found")

if __name__ == "__main__":
    debug_scan_page3()