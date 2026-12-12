# CADGENIUS - AI-Powered Intelligent CAD Assistant

CADGENIUS is an intelligent CAD assistant that integrates with AutoCAD to simplify drawing management, design validation, and engineering workflows.

## Key Features
- CAD File Management - Upload and manage DWG and DXF files.
- DesignGuardAI - Analyze drawings and identify design issues.
- Duplicate Detection - Detect duplicate LINE entities.
- Overlap Detection - Identify partially overlapping lines.
- Connectivity Detection - Identify unconnected LINE endpoints.
- AutoCAD Integration - Open and analyze drawings through AutoCAD.

## Technology Stack
- Python
- PySide6
- FastAPI
- AutoCAD
- ezdxf
- Matplotlib
- NumPy

## Running the Application
Backend: python -m uvicorn backend.main:app --reload
Desktop: python -m desktop.main

## Platform
Windows with AutoCAD installed.
