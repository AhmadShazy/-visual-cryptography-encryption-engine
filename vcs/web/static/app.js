document.addEventListener('DOMContentLoaded', () => {
    // -----------------------------------------------------------------
    // STATE VARIABLES
    // -----------------------------------------------------------------
    let encryptSecretBase64 = null;
    let generatedShare1Base64 = null;
    let generatedShare2Base64 = null;
    let lastSavedRunDir = null;

    let decryptShare1Base64 = null;
    let decryptShare2Base64 = null;



    // -----------------------------------------------------------------
    // TAB MANAGEMENT
    // -----------------------------------------------------------------
    const navButtons = document.querySelectorAll('.nav-btn');
    const tabPanels = document.querySelectorAll('.tab-panel');

    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTabId = btn.getAttribute('data-tab');

            // Toggle Nav Active state
            navButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Toggle Panel visibility
            tabPanels.forEach(panel => {
                panel.classList.remove('active');
                if (panel.id === targetTabId) {
                    panel.classList.add('active');
                }
            });
        });
    });

    // -----------------------------------------------------------------
    // FILE UPLOAD HELPERS
    // -----------------------------------------------------------------
    function fileToBase64(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.readAsDataURL(file);
            reader.onload = () => resolve(reader.result);
            reader.onerror = error => reject(error);
        });
    }

    function setupDropzone(dropzoneId, onSelectCallback) {
        const dropzone = document.getElementById(dropzoneId);
        if (!dropzone) return;

        const fileInput = dropzone.querySelector('input[type="file"]');
        const previewContainer = dropzone.querySelector('.preview-container, .preview-container-small');
        const previewImg = dropzone.querySelector('img');
        const removeBtn = dropzone.querySelector('.remove-btn, .remove-btn-small');
        const prompt = dropzone.querySelector('.dropzone-prompt');

        // Click to browse
        dropzone.addEventListener('click', (e) => {
            if (e.target === removeBtn || removeBtn.contains(e.target)) return;
            fileInput.click();
        });

        fileInput.addEventListener('change', async (e) => {
            if (e.target.files.length > 0) {
                const file = e.target.files[0];
                try {
                    const base64Str = await fileToBase64(file);
                    
                    // Show preview
                    previewImg.src = base64Str;
                    previewContainer.style.display = 'flex';
                    prompt.style.display = 'none';

                    onSelectCallback(base64Str, file.name);
                } catch (err) {
                    console.error("Error reading file:", err);
                    alert("Failed to load image file.");
                }
            }
        });

        // Drag events
        ['dragenter', 'dragover'].forEach(eventName => {
            dropzone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                dropzone.classList.add('dragover');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropzone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                dropzone.classList.remove('dragover');
            }, false);
        });

        dropzone.addEventListener('drop', async (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;

            if (files.length > 0) {
                const file = files[0];
                if (file.type.startsWith('image/')) {
                    try {
                        const base64Str = await fileToBase64(file);
                        
                        previewImg.src = base64Str;
                        previewContainer.style.display = 'flex';
                        prompt.style.display = 'none';

                        onSelectCallback(base64Str, file.name);
                    } catch (err) {
                        console.error("Error reading file:", err);
                        alert("Failed to load image file.");
                    }
                } else {
                    alert("Please drop a valid image file.");
                }
            }
        });

        // Remove button
        removeBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            fileInput.value = '';
            previewImg.src = '';
            previewContainer.style.display = 'none';
            prompt.style.display = 'flex';
            onSelectCallback(null, null);
        });
    }

    // -----------------------------------------------------------------
    // ENCRYPT TAB LOGIC
    // -----------------------------------------------------------------
    const btnEncrypt = document.getElementById('btn-encrypt');
    const encryptStatus = document.getElementById('encrypt-status');
    
    // Outputs
    const share1Placeholder = document.getElementById('share1-placeholder');
    const share1Preview = document.getElementById('share1-preview');
    const share2Placeholder = document.getElementById('share2-placeholder');
    const share2Preview = document.getElementById('share2-preview');

    // Metrics
    const metricOrigSize = document.getElementById('metric-orig-size');
    const metricShareSize = document.getElementById('metric-share-size');
    const metricS1Ratio = document.getElementById('metric-s1-ratio');
    const metricS2Ratio = document.getElementById('metric-s2-ratio');

    // Action buttons
    const btnSaveShares = document.getElementById('btn-save-shares');
    const btnOpenFolder = document.getElementById('btn-open-folder');

    // Setup secret upload
    setupDropzone('encrypt-dropzone', (base64Str, filename) => {
        encryptSecretBase64 = base64Str;
        
        // Clear outputs
        share1Preview.style.display = 'none';
        share1Placeholder.style.display = 'flex';
        share2Preview.style.display = 'none';
        share2Placeholder.style.display = 'flex';

        // Reset buttons
        btnSaveShares.disabled = true;
        btnOpenFolder.disabled = true;
        lastSavedRunDir = null;

        // Reset metrics
        metricOrigSize.textContent = 'N/A';
        metricShareSize.textContent = 'N/A';
        metricS1Ratio.textContent = 'N/A';
        metricS2Ratio.textContent = 'N/A';

        if (base64Str) {
            btnEncrypt.disabled = false;
            encryptStatus.textContent = `Ready to encrypt '${filename}'`;
            encryptStatus.className = 'status-message';
            
            // Get original image width and height using HTML image parsing
            const img = new Image();
            img.onload = () => {
                metricOrigSize.textContent = `${img.width} x ${img.height} px`;
            };
            img.src = base64Str;
        } else {
            btnEncrypt.disabled = true;
            encryptStatus.textContent = 'Awaiting secret image upload...';
            encryptStatus.className = 'status-message';
        }
    });

    // Click Encrypt
    btnEncrypt.addEventListener('click', async () => {
        if (!encryptSecretBase64) return;

        btnEncrypt.disabled = true;
        encryptStatus.textContent = "Encrypting secret using vectorized VCS...";
        encryptStatus.className = 'status-message processing';
        btnEncrypt.querySelector('.spinner').style.display = 'inline-block';
        btnEncrypt.querySelector('.btn-text').textContent = 'Encrypting...';

        try {
            const cipherSelect = document.getElementById('cipher-select');
            const cipher = cipherSelect ? cipherSelect.value : 'vcs';

            const res = await fetch('/api/encrypt', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    image: encryptSecretBase64,
                    cipher: cipher
                })
            });
            const data = await res.json();

            if (data.success) {
                generatedShare1Base64 = data.share1;
                generatedShare2Base64 = data.share2;

                // Show shares
                share1Placeholder.style.display = 'none';
                share1Preview.src = data.share1;
                share1Preview.style.display = 'block';

                share2Placeholder.style.display = 'none';
                share2Preview.src = data.share2;
                share2Preview.style.display = 'block';

                // Update Metrics
                metricOrigSize.textContent = `${data.stats.orig_width} x ${data.stats.orig_height} px`;
                metricShareSize.textContent = `${data.stats.share_width} x ${data.stats.share_height} px`;
                metricS1Ratio.textContent = `${data.stats.s1_black_ratio.toFixed(2)}% (Perfect 50.00%)`;
                metricS2Ratio.textContent = `${data.stats.s2_black_ratio.toFixed(2)}% (Perfect 50.00%)`;

                encryptStatus.textContent = "Encryption completed! Ready to save shares.";
                encryptStatus.className = 'status-message success';

                btnSaveShares.disabled = false;
            } else {
                encryptStatus.textContent = "Encryption failed: " + data.error;
                encryptStatus.className = 'status-message error';
                alert("Encryption failed: " + data.error);
            }
        } catch (err) {
            console.error(err);
            encryptStatus.textContent = "Encryption failed due to server error.";
            encryptStatus.className = 'status-message error';
        } finally {
            btnEncrypt.disabled = false;
            btnEncrypt.querySelector('.spinner').style.display = 'none';
            btnEncrypt.querySelector('.btn-text').textContent = 'Encrypt Secret Image';
        }
    });

    // Save shares to disk
    btnSaveShares.addEventListener('click', async () => {
        if (!generatedShare1Base64 || !generatedShare2Base64) return;

        btnSaveShares.disabled = true;
        encryptStatus.textContent = "Saving share files...";
        encryptStatus.className = 'status-message processing';

        try {
            const res = await fetch('/api/save', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    share1: generatedShare1Base64,
                    share2: generatedShare2Base64
                })
            });
            const data = await res.json();

            if (data.success) {
                lastSavedRunDir = data.folder_path;
                btnOpenFolder.disabled = false;

                encryptStatus.textContent = `Shares saved successfully in '${data.relative_path}'`;
                encryptStatus.className = 'status-message success';
                alert(`Shares saved successfully in:\n${data.folder_path}\n\nFiles: part1.png & part2.png`);
            } else {
                encryptStatus.textContent = "Saving failed: " + data.error;
                encryptStatus.className = 'status-message error';
                alert("Save failed: " + data.error);
            }
        } catch (err) {
            console.error(err);
            encryptStatus.textContent = "Save failed due to server connection error.";
            encryptStatus.className = 'status-message error';
        } finally {
            btnSaveShares.disabled = false;
        }
    });

    // Open Save folder
    btnOpenFolder.addEventListener('click', async () => {
        if (!lastSavedRunDir) return;
        try {
            await fetch('/api/open-folder', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ folder_path: lastSavedRunDir })
            });
        } catch (err) {
            console.error("Failed to open folder:", err);
        }
    });

    // -----------------------------------------------------------------
    // DECRYPT TAB LOGIC
    // -----------------------------------------------------------------
    const btnDecrypt = document.getElementById('btn-decrypt');
    const decryptStatus = document.getElementById('decrypt-status');
    const reconstructedPlaceholder = document.getElementById('reconstructed-placeholder');
    const reconstructedPreview = document.getElementById('reconstructed-preview');
    const btnDownloadSecret = document.getElementById('btn-download-secret');

    function checkSharesReady() {
        if (decryptShare1Base64 && decryptShare2Base64) {
            btnDecrypt.disabled = false;
            decryptStatus.textContent = "Both shares loaded. Ready to decrypt.";
            decryptStatus.className = 'status-message';
        } else {
            btnDecrypt.disabled = true;
            const missing = !decryptShare1Base64 ? "Share 1" : "Share 2";
            decryptStatus.textContent = `Awaiting upload of ${missing}...`;
            decryptStatus.className = 'status-message';
        }
    }

    setupDropzone('s1-dropzone', (base64Str) => {
        decryptShare1Base64 = base64Str;
        checkSharesReady();
    });

    setupDropzone('s2-dropzone', (base64Str) => {
        decryptShare2Base64 = base64Str;
        checkSharesReady();
    });

    // Toggle Decrypt Option visibility based on selected cipher
    const decryptCipherSelect = document.getElementById('decrypt-cipher-select');
    const chkEnhanceWrapper = document.getElementById('chk-enhance-wrapper');
    if (decryptCipherSelect && chkEnhanceWrapper) {
        decryptCipherSelect.addEventListener('change', () => {
            if (decryptCipherSelect.value === 'xor') {
                chkEnhanceWrapper.style.display = 'none';
            } else {
                chkEnhanceWrapper.style.display = 'flex';
            }
        });
    }

    // Decrypt Action Trigger
    btnDecrypt.addEventListener('click', async () => {
        if (!decryptShare1Base64 || !decryptShare2Base64) return;

        btnDecrypt.disabled = true;
        decryptStatus.textContent = "Performing pixel-wise decryption overlay...";
        decryptStatus.className = 'status-message processing';

        const chkEnhance = document.getElementById('chk-enhance');
        const enhance = chkEnhance ? chkEnhance.checked : false;

        const cipher = decryptCipherSelect ? decryptCipherSelect.value : 'vcs';

        try {
            const res = await fetch('/api/decrypt', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    share1: decryptShare1Base64,
                    share2: decryptShare2Base64,
                    cipher: cipher,
                    enhance: enhance
                })
            });
            const data = await res.json();

            if (data.success) {
                // Show reconstructed result
                reconstructedPlaceholder.style.display = 'none';
                reconstructedPreview.src = data.secret;
                reconstructedPreview.style.display = 'block';

                // Setup download button
                btnDownloadSecret.href = data.secret;
                btnDownloadSecret.style.display = 'block';

                if (data.has_mismatch) {
                    decryptStatus.textContent = "Decrypted successfully! Note: Share 2 was auto-resized to match Share 1.";
                    decryptStatus.className = 'status-message processing';
                } else {
                    decryptStatus.textContent = "Decryption complete! Secret image revealed.";
                    decryptStatus.className = 'status-message success';
                }
            } else {
                decryptStatus.textContent = "Decryption failed: " + data.error;
                decryptStatus.className = 'status-message error';
                alert("Decryption failed: " + data.error);
            }
        } catch (err) {
            console.error(err);
            decryptStatus.textContent = "Decryption failed due to server communication error.";
            decryptStatus.className = 'status-message error';
        } finally {
            btnDecrypt.disabled = false;
        }
    });
});
