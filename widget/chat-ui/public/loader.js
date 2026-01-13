(function () {
    // Configuration - In prod this points to your hosted domain
    const CHAT_HOST = "http://localhost:5173"; // Vite dev server default
    const IFRAME_URL = `${CHAT_HOST}/index.html`;

    // 1. Get Config from the script tag
    const currentScript = document.currentScript;
    const apiKey = currentScript.getAttribute("data-api-key");
    const appType = currentScript.getAttribute("data-app-type") || "default";

    if (!apiKey) {
        console.error("MultiTenantWidget: API Key is missing.");
        return;
    }

    // 2. Create Iframe
    const iframe = document.createElement("iframe");
    iframe.src = `${IFRAME_URL}?api_key=${apiKey}&app_type=${appType}`;
    iframe.style.position = "fixed";
    iframe.style.bottom = "20px";
    iframe.style.right = "20px";
    iframe.style.width = "60px"; // Start closed (launcher only)
    iframe.style.height = "60px";
    iframe.style.border = "none";
    iframe.style.zIndex = "999999";
    iframe.style.boxShadow = "none";
    iframe.id = "mt-chat-widget";

    document.body.appendChild(iframe);

    // 3. Listen for Messages from Iframe
    window.addEventListener("message", async (event) => {
        // Security check: ensure event.origin matches CHAT_HOST
        // if (event.origin !== CHAT_HOST) return; // Uncomment in prod

        const data = event.data;
        if (!data || !data.type) return;

        if (data.type === "TOGGLE_WINDOW") {
            if (data.isOpen) {
                iframe.style.width = "400px";
                iframe.style.height = "600px";
                iframe.style.boxShadow = "0 4px 12px rgba(0,0,0,0.15)";
                iframe.style.borderRadius = "12px";
            } else {
                iframe.style.width = "60px";
                iframe.style.height = "60px";
                iframe.style.boxShadow = "none";
                iframe.style.borderRadius = "0";
            }
        }

        if (data.type === "CAPTURE_SCREEN") {
            // Check if html2canvas is already loaded
            if (window.html2canvas) {
                takeScreenshot(data.conversationId);
                return;
            }

            // Prevent double-loading
            if (document.getElementById("mt-html2canvas-script")) {
                console.log("MultiTenantWidget: html2canvas is loading...");
                return;
            }

            const script = document.createElement("script");
            script.id = "mt-html2canvas-script";
            script.src = "https://html2canvas.hertzen.com/dist/html2canvas.min.js";
            script.crossOrigin = "anonymous"; // Try to help with CORS

            script.onload = () => {
                console.log("MultiTenantWidget: html2canvas loaded.");
                takeScreenshot(data.conversationId);
            };

            script.onerror = () => {
                console.error("MultiTenantWidget: Failed to load html2canvas.");
                // Tell iframe it failed?
            };

            document.head.appendChild(script);
        }
    });

    async function takeScreenshot(conversationId) {
        try {
            const canvas = await html2canvas(document.body, {
                useCORS: true,
                logging: false
            });
            const base64Image = canvas.toDataURL("image/png");

            // Send back to iframe
            const iframeWin = document.getElementById("mt-chat-widget").contentWindow;
            iframeWin.postMessage({
                type: "SCREENSHOT_CAPTURED",
                image: base64Image,
                conversationId: conversationId
            }, "*");
        } catch (err) {
            console.error("Screenshot failed", err);
        }
    }
})();
