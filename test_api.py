"""
Example script to test the Fashion Attribute Extraction API
"""
import requests
import json
import os

BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test the health check endpoint"""
    print("Testing health check endpoint...")
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
    return response.status_code == 200

def test_single_image(image_path):
    """Test single image extraction"""
    print(f"Testing single image extraction with: {image_path}")
    
    if not os.path.exists(image_path):
        print(f"Error: Image file not found: {image_path}\n")
        return False
    
    with open(image_path, 'rb') as f:
        files = {'image': f}
        response = requests.post(f"{BASE_URL}/api/extract", files=files)
    
    print(f"Status: {response.status_code}")
    data = response.json()
    
    if data.get('success'):
        print("✓ Success!")
        print(f"Extracted attributes:\n{json.dumps(data.get('data', {}), indent=2)}\n")
    else:
        print(f"✗ Error: {data.get('error', 'Unknown error')}\n")
    
    return data.get('success', False)

def test_batch_images(image_paths):
    """Test batch image extraction"""
    print(f"Testing batch image extraction with {len(image_paths)} images...")
    
    files = []
    for path in image_paths:
        if os.path.exists(path):
            files.append(('images', open(path, 'rb')))
        else:
            print(f"Warning: Image file not found: {path}")
    
    if not files:
        print("Error: No valid image files found\n")
        return False
    
    response = requests.post(f"{BASE_URL}/api/extract-batch", files=files)
    
    # Close file handles
    for _, f in files:
        f.close()
    
    print(f"Status: {response.status_code}")
    data = response.json()
    
    if data.get('success'):
        print(f"✓ Success! Processed {data.get('total', 0)} images")
        print(f"Successful: {data.get('successful', 0)}")
        print(f"Failed: {data.get('total', 0) - data.get('successful', 0)}\n")
        
        for result in data.get('results', []):
            status = "✓" if result.get('success') else "✗"
            print(f"{status} {result.get('filename')}: {result.get('error', 'Success')}")
    else:
        print(f"✗ Error: {data.get('error', 'Unknown error')}\n")
    
    return data.get('success', False)

if __name__ == "__main__":
    print("=" * 60)
    print("Fashion Attribute Extraction API Test Script")
    print("=" * 60)
    print()
    
    # Test health check
    if not test_health_check():
        print("Health check failed. Make sure the server is running.")
        exit(1)
    
    # Test single image (if download.jpeg exists)
    if os.path.exists("download.jpeg"):
        test_single_image("download.jpeg")
    else:
        print("Skipping single image test (download.jpeg not found)")
        print("To test, place an image file named 'download.jpeg' in the project root\n")
    
    # Test batch images (if multiple images exist)
    test_images = ["download.jpeg"]  # Add more image paths here
    existing_images = [img for img in test_images if os.path.exists(img)]
    
    if len(existing_images) > 0:
        test_batch_images(existing_images)
    else:
        print("Skipping batch test (no test images found)")
        print("To test, place image files in the project root\n")
    
    print("=" * 60)
    print("Testing complete!")
    print("=" * 60)

