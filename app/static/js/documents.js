document.addEventListener('DOMContentLoaded', () => {
    const tableBody = document.getElementById('table-body');
    const statusBox = document.getElementById('upload-status');

    const setStatus = (text, success = true) => {
        if (statusBox) {
            statusBox.textContent = text;
            statusBox.className = success ? "mt-2 text-success" : "mt-2 text-danger";
        }
    };

    const handleUpload = (formId, inputId, modalId, simulateOCR = false) => {
        const form = document.getElementById(formId);
        const input = document.getElementById(inputId);

        form.addEventListener('submit', async (event) => {
            event.preventDefault();

            const file = input.files[0];
            if (!file) {
                setStatus("⚠️ Wybierz plik przed wysłaniem.", false);
                return;
            }

            const formData = new FormData();
            formData.append("file", file);

            try {
                if (simulateOCR) {
                    setStatus("🔍 Trwa analiza OCR zdjęcia...");
                    await new Promise(resolve => setTimeout(resolve, 3000)); // symulacja OCR
                }

                const response = await fetch("/documents/upload", {
                    method: "POST",
                    body: formData
                });

                if (!response.ok) throw new Error("Błąd serwera");

                const data = await response.json();
                const filePath = data.file_path;
                const message = data.message;

                setStatus("✅ " + message, true);

                const shortPath = filePath.length > 100 ? filePath.slice(0, 100) + "..." : filePath;

                const newRow = document.createElement("tr");
                newRow.innerHTML = `
                    <td>${tableBody.children.length + 1}</td>
                    <td title="${filePath}">${shortPath}</td>
                `;
                tableBody.appendChild(newRow);

                input.value = "";
                const modal = bootstrap.Modal.getInstance(document.getElementById(modalId));
                modal.hide();
            } catch (err) {
                setStatus("❌ Nie udało się zapisać pliku.", false);
                console.error(err);
            }
        });
    };

    handleUpload("upload-document-form", "documentInput", "uploadDocumentModal");
    handleUpload("upload-image-form", "imageInput", "uploadImageModal", true); // OCR

    const ragRefreshBtn = document.getElementById("rag-refresh-btn");

    if (ragRefreshBtn) {
        ragRefreshBtn.addEventListener("click", async () => {
            ragRefreshBtn.disabled = true;
            ragRefreshBtn.innerText = "⏳ Aktualizowanie...";
            setStatus("");

            await new Promise(resolve => setTimeout(resolve, 3000));

            try {
                const response = await fetch("/documents/rag-refresh", {
                    method: "POST"
                });

                if (!response.ok) throw new Error("Błąd podczas aktualizacji RAG");

                const result = await response.json();
                setStatus("✅ RAG zaktualizowany: " + result.message);
            } catch (error) {
                setStatus("❌ Nie udało się zaktualizować RAG.", false);
                console.error(error);
            } finally {
                ragRefreshBtn.disabled = false;
                ragRefreshBtn.innerText = "Zaaktualizuj RAG";
            }
        });
    }
});
