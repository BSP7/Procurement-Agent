from app.core.config import settings


def main():
    print(f"Project: {settings.PROJECT_NAME}")
    print(f"Database URL: {settings.DATABASE_URL}")
    print("Environment variables loaded successfully.")


if __name__ == "__main__":
    main()
