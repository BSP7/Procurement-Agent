# Agentic AI Procurement Platform

A production-ready Enterprise Agentic AI Platform for managing procurement tasks autonomously using LangGraph, FastAPI, and React.

## Phase 1: MVP Setup

This project uses a clean architecture with:
- **Frontend**: React + Vite + TypeScript, Tailwind CSS, React Query, Zustand
- **Backend**: FastAPI, SQLAlchemy, SQLite, LangGraph
- **Infrastructure**: Docker Compose

## How to Run

```bash
docker-compose up -d --build
```
- Frontend is accessible at `http://localhost:5173`
- Backend API is accessible at `http://localhost:8000/docs`
