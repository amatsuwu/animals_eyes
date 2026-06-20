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

#### 關於「自定義像素轉換比例」的批判性探討 (Critical Analysis)
在缺乏 Ground Truth (實際物理參考物或深度資訊) 的情況下，我們能否**假設圖片處於同一個平面，並自定義 1 pixel = 5 mm 進行合理性檢查？**

**答案是：在特定假設下可以，但在嚴格的測量學 (Metrology) 定義上存在破綻。**

- **為什麼可以 (學術與合理性檢查情境)**：
  如果你在報告或程式碼中**明確聲明假設**（即「假設兩隻動物處於與相機鏡頭完全平行的同一平面上（共面），且與相機距離等深」），那麼自定義一個轉換比例 (如 `1 pixel = 5 mm`) 來進行物理單位的換算與程式碼邏輯驗證是完全合理的。這可以證明你的「距離換算演算法」是正確運作的。
  *（註：本專案的 `app/measure.py` 已支援 `--pixel_to_mm` 參數供你進行此類驗證。）*

- **為什麼不行 (嚴格測量學批判)**：
  1. **透視變形 (Perspective Distortion)**：真實世界的照片具有透視感 (近大遠小)。即使兩隻動物並排，只要一隻稍微靠近鏡頭，它身上的 `1 pixel` 所代表的實際物理距離就會比另一隻小。這導致使用單一全局比例尺是錯誤的。
  2. **非正交投影 (Non-orthographic Projection)**：除非使用特定的遠心鏡頭 (Telecentric Lens)，否則影像邊緣的像素與中心的像素在對應物理距離上會產生形變。
  3. **缺乏校正物 (Missing Calibration Target)**：在標準的影像測量中，畫面內必須放置一個已知尺寸的「校正板 (如棋盤格)」或「比例尺」，透過相機內參 (Intrinsic) 校正後，才能得出有意義的 mm 數值。

**結論**：將像素乘以 5 作為 mm 輸出，作為程式撰寫與概念驗證 (PoC) 是**可以接受的**，但請務必在 README 或是報告中加入上述的「假設前提與限制聲明」，這會展現你對測量學具備批判性思維 (Critical Thinking) 與專業度。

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
