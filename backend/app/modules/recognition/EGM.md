# Recognition

## Overview
Photo scans of fresh food. A photo is cleaned, stored and analysed in the background by ONNX models with a Gemini cross-check; the user then reviews the result, and the confirmed items become inventory entries. Only the fruit and vegetable classifier sets a freshness state; every other food stays unchecked until the user sets one.

## Subdirectories & Boundaries
- application: [./application/EGM.md](./application/EGM.md) - open, run, read and confirm a scan; keep corrected crops
- domain: [./domain/EGM.md](./domain/EGM.md) - scan entities, the AI and storage ports, and the human-confirmation rules
- infrastructure: [./infrastructure/EGM.md](./infrastructure/EGM.md) - upload cleaning, scan tables and repository, photo storage, and the AI adapters below it
- interfaces: [./interfaces/EGM.md](./interfaces/EGM.md) - the /vision/scans routes and the scan quotas
