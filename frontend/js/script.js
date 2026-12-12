const API_URL = "http://127.0.0.1:8000";

// Open AutoCAD
document.getElementById("openAutoCAD").addEventListener("click", async () => {
    const status = document.getElementById("status");

    status.textContent = "Opening AutoCAD...";

    try {
        const response = await fetch(`${API_URL}/autocad/open`, {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to open AutoCAD");
        }

        status.textContent = data.message;

    } catch (error) {
        status.textContent = "Error: " + error.message;
    }
});


// Upload CAD Drawing
document.getElementById("uploadDrawing").addEventListener("click", async () => {
    const fileInput = document.getElementById("cadFile");
    const status = document.getElementById("status");

    if (!fileInput.files.length) {
        status.textContent = "Please select a CAD file first.";
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    status.textContent = "Uploading drawing...";

    try {
        const response = await fetch(`${API_URL}/upload`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed");
        }

        status.textContent = data.message;

    } catch (error) {
        status.textContent = "Error: " + error.message;
    }
});