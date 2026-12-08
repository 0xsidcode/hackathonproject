# Project MedSupply — AI-Powered Healthcare Supply Intelligence

## Overview
**Project MedSupply** solves the last-mile healthcare supply-chain crisis by predicting essential medicine shortages before they occur, preventing expiry wastage, and coordinating automated redistribution across healthcare facilities.

## Core Capabilities
1. **Predictive Stockout Intelligence:** Computes facility-level burn rates and days-of-cover to flag critical shortages (`≤ 5 days`) ahead of depletion.
2. **Expiry & Wastage Tracking:** Identifies slow-moving stock at risk of expiring before consumption and prioritizes it for transfer.
3. **Smart Resource Redistribution:** Automatically matches surplus facilities with deficit facilities while protecting the donor's 14-day safety buffer.
4. **Intelligent Procurement Planning:** Calculates supplier purchase orders factoring in vendor lead times and post-transfer inventory levels.
5. **AI Decision Intelligence:** Generates clear, human-readable operational explanations for every recommended action.

## Quick Start
1. **Run the Backend (FastAPI):**
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```
   The API will be available at `http://127.0.0.1:8000` (API docs at `http://127.0.0.1:8000/docs`).

2. **Open the Frontend:**
   Open `frontend/index.html` directly in your browser (or serve it with `python3 -m http.server 3000` inside `frontend/`).
