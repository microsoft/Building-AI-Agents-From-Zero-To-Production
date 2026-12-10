"""Upload the course employee directory to a project-scoped Foundry vector store."""

import os
from pathlib import Path

from azure.ai.projects import AIProjectClient
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

DATA_FILE = Path(__file__).resolve().parent / "data" / "employees.md"


def main() -> None:
    load_dotenv()
    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT") or os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    if not endpoint:
        raise ValueError("Set FOUNDRY_PROJECT_ENDPOINT in the repository-root .env first.")

    with (
        DATA_FILE.open("rb") as directory,
        AzureCliCredential() as credential,
        AIProjectClient(endpoint=endpoint, credential=credential) as project,
        project.get_openai_client() as client,
    ):
        store = client.vector_stores.create(name="zava-employee-directory")
        print(f"Created vector store {store.id}. Uploading {DATA_FILE.name}...")
        batch = client.vector_stores.file_batches.upload_and_poll(
            vector_store_id=store.id, files=[directory]
        )
        if batch.status != "completed" or batch.file_counts.completed != 1:
            raise RuntimeError(
                f"Indexing did not complete in store {store.id}: {batch.status}, {batch.file_counts}"
            )
        print(f"Add this line to your .env file:\nVECTOR_STORE_ID={store.id}")


if __name__ == "__main__":
    main()
