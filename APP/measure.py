import json
import math
import csv
import os
import argparse

def calculate_centroid(points):
    """計算多邊形的幾何中心點"""
    x_coords = [p[0] for p in points]
    y_coords = [p[1] for p in points]
    center_x = sum(x_coords) / len(points)
    center_y = sum(y_coords) / len(points)
    return (center_x, center_y)

def calculate_euclidean_distance(pt1, pt2):
    """計算兩點之間的歐式距離"""
    return math.sqrt((pt2[0] - pt1[0])**2 + (pt2[1] - pt1[1])**2)

def process_annotation(json_path):
    """解析 JSON 並計算題目要求的距離"""
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    # 建立一個字典來儲存中心點位置
    centroids = {}
    
    for shape in data.get('shapes', []):
        label = shape['label']
        points = shape['points']
        # 排除身體輪廓，我們只算眼睛的中心點來測距
        if "eye" in label:
            centroids[label] = calculate_centroid(points)
            
    results = []
    image_name = data.get('imagePath', os.path.basename(json_path).replace('.json', '.jpg'))
    
    # 1. 測量每隻動物雙眼的距離
    if 'dog_1_left_eye' in centroids and 'dog_1_right_eye' in centroids:
        dist = calculate_euclidean_distance(centroids['dog_1_left_eye'], centroids['dog_1_right_eye'])
        results.append({'image': image_name, 'measurement': 'dog_1_eyes_distance', 'distance_px': round(dist, 2)})
        
    if 'cat_1_left_eye' in centroids and 'cat_1_right_eye' in centroids:
        dist = calculate_euclidean_distance(centroids['cat_1_left_eye'], centroids['cat_1_right_eye'])
        results.append({'image': image_name, 'measurement': 'cat_1_eyes_distance', 'distance_px': round(dist, 2)})
        
    # 2. 測量任意兩隻動物右眼的距離 (dog_1_right_eye vs cat_1_right_eye)
    if 'dog_1_right_eye' in centroids and 'cat_1_right_eye' in centroids:
        dist = calculate_euclidean_distance(centroids['dog_1_right_eye'], centroids['cat_1_right_eye'])
        results.append({'image': image_name, 'measurement': 'dog_1_to_cat_1_right_eye_distance', 'distance_px': round(dist, 2)})
        
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Image Segmentation Metrology Task")
    parser.add_argument("--data_dir", type=str, default="../sample_data", help="Path to JSON annotation directory")
    parser.add_argument("--output", type=str, default="../measurement_results.csv", help="Path to output CSV")
    args = parser.parse_args()
    
    data_dir = args.data_dir
    if not os.path.exists(data_dir):
        print(f"Directory {data_dir} does not exist.")
        exit(1)

    json_files = [f for f in os.listdir(data_dir) if f.endswith('.json')]
    
    all_results = []
    
    for jf in json_files:
        json_path = os.path.join(data_dir, jf)
        file_results = process_annotation(json_path)
        all_results.extend(file_results)
        
    # 產出 CSV 檔案
    csv_path = args.output
    with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['image', 'measurement', 'distance_px']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for row in all_results:
            writer.writerow(row)
            
    print(f"計算完成！共處理 {len(json_files)} 個檔案，結果已儲存至 {csv_path}")
