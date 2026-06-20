# Metrology Image Segmentation Project

## 專案介紹 (Project Introduction)
本專案為一個將圖像分割 (Image Segmentation) 模型的輸出應用於實際測量學 (Metrology) 的任務。透過分析由標註工具 (如 X-AnyLabeling) 所生成的 JSON 標註檔案，本專案可自動計算出圖片中不同動物眼睛的距離。

這個專案展示了如何結合計算機視覺標註資料與幾何學，來達成自動化量測的目標。

## 技術棧說明 (Tech Stack)
- **程式語言**: Python 3
- **資料處理**: 原生 `json`, `csv`, `math` 模組，無須額外安裝龐大的第三方資料處理函式庫即可輕量化運行。
- **標註工具**: [X-AnyLabeling](https://github.com/cvhub520/x-anylabeling) (用於前置生成標註點位資料)
- **AI 模型 (標註過程中使用)**: SAM (Segment Anything Model) 或 YOLOv8-seg 等分割模型，透過輔助標註功能框出特徵區域。

## AI 模型使用與評估標準說明

### 使用什麼 AI 模型，為什麼？
在標註此類任務時，通常使用 **SAM (Segment Anything Model)**。
**原因**：
SAM 具有強大的零樣本 (Zero-shot) 分割能力。在 X-AnyLabeling 中，使用者只需在動物的眼睛或輪廓上點擊一個提示點 (Point Prompt)，SAM 就能自動且精確地生成該區域的多邊形 (Polygon) 輪廓。相較於傳統手動描繪邊緣，使用 SAM 可以大幅提升標註速度與準確度，確保我們所提取的特徵區塊（如眼睛）是貼合真實形狀的。

### 評估標準公式是什麼？
在圖像分割與後續的測量任務中，我們通常關注分割的精準度與量測的誤差。
1. **分割評估標準 (IoU - Intersection over Union)**：
   用於評估模型預測的分割區域與真實區域的重合程度。
   $$IoU = \frac{Area \ of \ Overlap}{Area \ of \ Union}$$
2. **量測誤差評估 (MAE 或 RMSE)**：
   評估演算法計算出的距離與實際物理距離或基準距離(Ground Truth)的誤差。
   $$MAE = \frac{1}{n}\sum_{i=1}^{n}|y_i - \hat{y}_i|$$

## 量測的方式與公式、行動指南驗證

### 量測方式與公式
因為我們標註的眼睛是「多邊形 (Polygon)」區塊，而非單一點位，為了代表眼睛的確切位置，我們計算該多邊形的**幾何中心點 (Centroid)**：
1. **中心點公式**：
   $$Center(X, Y) = \left( \frac{\sum_{i=1}^{n} x_i}{n}, \frac{\sum_{i=1}^{n} y_i}{n} \right)$$
   (將所有頂點的 X 座標加總除以頂點數量，Y 座標同理)

2. **歐式距離公式 (Euclidean Distance)**：
   取得各部位的中心點後，計算兩點間的像素距離：
   $$Distance = \sqrt{(X_2 - X_1)^2 + (Y_2 - Y_1)^2}$$

### 如何驗證行動指南 (Action Plan)
1. **資料解析 (Data Parsing) 驗證**：檢查 JSON 讀取後的 `shapes` 是否有漏抓或多抓 label，確保所有的 `points` 陣列完整。
2. **中心點計算 (Centroid Calculation) 驗證**：可以將計算出的中心點座標重新繪製 (Overlay) 回原圖上，肉眼確認中心點是否確實落在眼睛的幾何中心。
3. **距離計算 (Distance Calculation) 驗證**：挑選幾組圖片使用影像處理軟體 (如 ImageJ 或 Photoshop) 的尺規工具手動量測距離，並與程式計算出的結果比對，確保誤差在合理範圍內。

## 系統架構圖 (System Architecture)

```mermaid
graph TD
    A[輸入圖片] --> B[X-AnyLabeling 標註工具]
    B --> C{AI 模型輔助標註<br/>e.g., SAM}
    C --> D[產生 JSON 標註檔]
    D --> E[Python 解析程式 app/measure.py]
    E --> F[計算多邊形中心點]
    F --> G[計算歐式距離]
    G --> H[匯出 measurement_results.csv]
```

## 本地運行步驟 (Local Run Steps)

1. **複製專案**：
   ```bash
   git clone <你的 GitHub Repo 網址>
   cd metrology_project
   ```

2. **確認 Python 環境**：
   確保系統已安裝 Python 3.7+。

3. **放置資料**：
   確認 `sample_data` 資料夾內有對應的 `.json` 標註檔案。

4. **執行測量程式**：
   ```bash
   python3 app/measure.py --data_dir sample_data --output measurement_results.csv
   ```
   *註：執行後會在根目錄生成 `measurement_results.csv`。*

## Docker 部署指令

若您希望在隔離環境中執行此腳本，可以使用以下指令建立並執行 Docker 容器：

1. **建立 Docker 映像檔** (如果目錄下有 Dockerfile)：
   ```bash
   # (本專案非常輕量，也可直接使用官方 python 映像檔執行)
   docker run -it --rm -v $(pwd):/app -w /app python:3.9 python app/measure.py --data_dir sample_data --output measurement_results.csv
   ```

## API 文件連結
此專案目前為本地腳本，無公開 API 路由。若後續將其封裝為 FastAPI / Flask 服務，API 文件將預設部署於：
- [http://localhost:8000/docs](http://localhost:8000/docs) (Swagger UI)

## 測試帳號資訊
本系統為資料處理腳本，無需帳號密碼登入即可執行。
- **測試帳號**：無
- **測試密碼**：無
