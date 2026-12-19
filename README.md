# 🛡️ MuleGuard — Cross-Bank Mule Network Detection (FIN06)

**Hackday 2.0 | FinTech for Social Good (Challenge ID: FIN06)**

## 🌐 Live Deployed Application
   # Open Live MuleGuard Web App : https://evasive-mule-guard-flow.base44.app

## 📌 Overview
**MuleGuard** detects cross-bank money-mule networks using graph cycle analysis and explainable weighted risk scoring without relying on real PII.

## ⚙️ Detection Logic & Results
- **Dataset:** 54 synthetic accounts & 210 transactions (6 planted mule accounts: `X001`–`X006`).
- **Scoring Rules (0–100):** Circular Transaction Loop (+35), Rapid Incoming Transactions (+30), Rapid Fund Movement (+25), High Transaction Activity (+10).
- **Benchmark Performance:** 100% Precision, 100% Recall, 100% Accuracy, 0 False Positives.
