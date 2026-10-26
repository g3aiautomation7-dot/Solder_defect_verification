//  // -------------------- DOM ELEMENTS --------------------

// const referenceInput = document.getElementById("referenceInput");
// const uploadReferenceBtn = document.getElementById("uploadReferenceBtn");
// const referenceBadge = document.getElementById("referenceBadge");
// const referenceInfo = document.getElementById("referenceInfo");

// const canvas = document.getElementById("roiCanvas");
// const ctx = canvas.getContext("2d");
// const canvasPlaceholder = document.getElementById("canvasPlaceholder");

// const roiList = document.getElementById("roiList");
// const roiCount = document.getElementById("roiCount");

// const drawModeBtn = document.getElementById("drawModeBtn");
// const selectModeBtn = document.getElementById("selectModeBtn");
// const cancelSelectionBtn = document.getElementById("cancelSelectionBtn");

// drawModeBtn.addEventListener("click", () => {
//     setMode("draw");
// });

// selectModeBtn.addEventListener("click", () => {
//     setMode("select");
// });

// const renameRoiBtn = document.getElementById("renameRoiBtn");
// const deleteRoiBtn = document.getElementById("deleteRoiBtn");
// const saveRoisBtn = document.getElementById("saveRoisBtn");

// const testInput = document.getElementById("testInput");
// const testInfo = document.getElementById("testInfo");
// const inspectBtn = document.getElementById("inspectBtn");
// // const inspectBtn = {
// //     disabled: false,
// //     textContent: "Run inspection"
// // };

// const inspectionError = document.getElementById("inspectionError");
// const resultsSection = document.getElementById("resultsSection");
// const resultsTable = document.getElementById("resultsTable");

// const overallStatus = document.getElementById("overallStatus");
// const overallBadge = document.getElementById("overallBadge");
// const resultSummaryText = document.getElementById("resultSummaryText");

// const resultImage = document.getElementById("resultImage");
// const openResultLink = document.getElementById("openResultLink");

// const toastElement = document.getElementById("toast");
// const editorHint = document.getElementById("editorHint");

// const inspectionTab = document.getElementById("inspectionTab");
// const configurationTab = document.getElementById("configurationTab");
// const inspectionPage = document.getElementById("inspectionPage");
// const configurationPage = document.getElementById("configurationPage");


// // -------------------- APPLICATION STATE --------------------

// let rois = {};
// let savedRoisSnapshot = "{}";

// let selectedRoi = null;
// let mode = "select";

// let referenceImage = null;

// let isPointerDown = false;
// let dragStart = null;
// let dragEnd = null;
// let dragAction = null;

// let toastTimer = null;
// let isInspecting = false;

// const MIN_ROI_SIZE = 5;
// const HANDLE_SIZE = 14;


// // -------------------- GENERAL UTILITIES --------------------

// function showToast(message, isError = false) {
//     toastElement.textContent = message;

//     toastElement.classList.toggle("error", isError);
//     toastElement.classList.add("show");

//     clearTimeout(toastTimer);

//     toastTimer = setTimeout(() => {
//         toastElement.classList.remove("show");
//     }, 3000);
// }


// async function apiRequest(url, options = {}) {
//     const response = await fetch(url, options);

//     const data = await response.json().catch(() => ({}));

//     if (!response.ok) {
//         throw new Error(data.error || "The request failed.");
//     }

//     return data;
// }


// function cloneRoi(roi) {
//     return {
//         x: Number(roi.x),
//         y: Number(roi.y),
//         width: Number(roi.width),
//         height: Number(roi.height)
//     };
// }


// function hasUnsavedChanges() {
//     return JSON.stringify(rois) !== savedRoisSnapshot;
// }


// function updateSaveButton() {
//     const changed = hasUnsavedChanges();

//     saveRoisBtn.disabled = !referenceImage || !changed;

//     saveRoisBtn.textContent = changed
//         ? "Save all ROIs *"
//         : "Save all ROIs";
// }


// // function updateInspectionButton() {
// //     inspectBtn.disabled =
// //         isInspecting ||
// //         !referenceImage ||
// //         !testInput.files.length ||
// //         Object.keys(rois).length === 0 ||
// //         hasUnsavedChanges();
// // }

// function updateInspectionButton() {
//     if (!inspectBtn) {
//         console.error('Element with id="inspectBtn" was not found.');
//         return;
//     }

//     inspectBtn.disabled =
//         isInspecting ||
//         !referenceImage ||
//         !testInput.files.length ||
//         Object.keys(rois).length === 0 ||
//         hasUnsavedChanges();
// }


// function updateRoiActions() {
//     const hasSelection =
//         selectedRoi !== null &&
//         Object.prototype.hasOwnProperty.call(rois, selectedRoi);

//     renameRoiBtn.disabled = !hasSelection;
//     deleteRoiBtn.disabled = !hasSelection;
// }


// // -------------------- EDITOR MODE --------------------

// function setMode(nextMode) {
//     mode = nextMode;
//     console.log("ROI editor mode:", mode);

//     drawModeBtn.classList.toggle("primary", mode === "draw");
//     drawModeBtn.classList.toggle("secondary", mode !== "draw");

//     selectModeBtn.classList.toggle("primary", mode === "select");
//     selectModeBtn.classList.toggle("secondary", mode !== "select");

//     canvas.classList.toggle("select-mode", mode === "select");

//     if (mode === "draw") {
//         editorHint.textContent =
//             "Draw mode: click and drag on the image. Release the mouse to name your new ROI.";
//         canvas.style.cursor = "crosshair";
//     } else {
//         editorHint.textContent =
//             "Select mode: click an ROI to select it. Drag inside to move it, or drag the bottom-right handle to resize it.";
//         canvas.style.cursor = "default";
//     }
// }


// // -------------------- CANVAS COORDINATES --------------------

// // function getCanvasPoint(event) {
// //     const rect = canvas.getBoundingClientRect();

// //     if (!rect.width || !rect.height) {
// //         return { x: 0, y: 0 };
// //     }

// //     return {
// //         x: Math.max(
// //             0,
// //             Math.min(
// //                 canvas.width,
// //                 (event.clientX - rect.left) * canvas.width / rect.width
// //             )
// //         ),
// //         y: Math.max(
// //             0,
// //             Math.min(
// //                 canvas.height,
// //                 (event.clientY - rect.top) * canvas.height / rect.height
// //             )
// //         )
// //     };
// // }


// function getCanvasPoint(event) {
//     const rect = canvas.getBoundingClientRect();

//     if (!rect.width || !rect.height || !canvas.width || !canvas.height) {
//         return { x: 0, y: 0 };
//     }

//     const scaleX = canvas.width / rect.width;
//     const scaleY = canvas.height / rect.height;

//     return {
//         x: Math.max(
//             0,
//             Math.min(
//                 canvas.width,
//                 (event.clientX - rect.left) * scaleX
//             )
//         ),
//         y: Math.max(
//             0,
//             Math.min(
//                 canvas.height,
//                 (event.clientY - rect.top) * scaleY
//             )
//         )
//     };
// }



// function pointInRoi(point, roi) {
//     return (
//         point.x >= roi.x &&
//         point.x <= roi.x + roi.width &&
//         point.y >= roi.y &&
//         point.y <= roi.y + roi.height
//     );
// }


// function isOnResizeHandle(point, roi) {
//     const handleSize = Math.max(
//         HANDLE_SIZE,
//         canvas.width / 100
//     );

//     const handleX = roi.x + roi.width;
//     const handleY = roi.y + roi.height;

//     return (
//         Math.abs(point.x - handleX) <= handleSize &&
//         Math.abs(point.y - handleY) <= handleSize
//     );
// }


// function hitTestRoi(point) {
//     if (
//         selectedRoi &&
//         rois[selectedRoi] &&
//         pointInRoi(point, rois[selectedRoi])
//     ) {
//         return selectedRoi;
//     }

//     const names = Object.keys(rois);

//     for (let i = names.length - 1; i >= 0; i--) {
//         const name = names[i];

//         if (pointInRoi(point, rois[name])) {
//             return name;
//         }
//     }

//     return null;
// }


// // -------------------- DRAW CANVAS --------------------

// function renderCanvas() {
//     if (!referenceImage || !referenceImage.complete) {
//         return;
//     }

//     ctx.clearRect(0, 0, canvas.width, canvas.height);

//     ctx.drawImage(
//         referenceImage,
//         0,
//         0,
//         canvas.width,
//         canvas.height
//     );

//     for (const [name, roi] of Object.entries(rois)) {
//         const selected = name === selectedRoi;
//         const color = selected ? "#315efb" : "#16a36a";

//         ctx.save();

//         ctx.lineWidth = Math.max(2, canvas.width / 900);
//         ctx.strokeStyle = color;

//         if (selected) {
//             ctx.fillStyle = "rgba(49, 94, 251, 0.12)";
//             ctx.fillRect(
//                 roi.x,
//                 roi.y,
//                 roi.width,
//                 roi.height
//             );
//         }

//         ctx.strokeRect(
//             roi.x,
//             roi.y,
//             roi.width,
//             roi.height
//         );

//         if (selected) {
//             const handleSize = Math.max(10, canvas.width / 100);

//             ctx.fillStyle = "#ffffff";
//             ctx.fillRect(
//                 roi.x + roi.width - handleSize / 2,
//                 roi.y + roi.height - handleSize / 2,
//                 handleSize,
//                 handleSize
//             );

//             ctx.strokeStyle = color;
//             ctx.lineWidth = 2;

//             ctx.strokeRect(
//                 roi.x + roi.width - handleSize / 2,
//                 roi.y + roi.height - handleSize / 2,
//                 handleSize,
//                 handleSize
//             );
//         }

//         const fontSize = Math.max(12, canvas.width / 100);

//         ctx.font = `bold ${fontSize}px Arial`;

//         const labelWidth = ctx.measureText(name).width + 12;
//         const labelHeight = fontSize + 10;

//         const labelY = Math.max(
//             0,
//             roi.y - labelHeight
//         );

//         ctx.fillStyle = color;

//         ctx.fillRect(
//             roi.x,
//             labelY,
//             labelWidth,
//             labelHeight
//         );

//         ctx.fillStyle = "#ffffff";

//         ctx.fillText(
//             name,
//             roi.x + 6,
//             labelY + fontSize + 1
//         );

//         ctx.restore();
//     }

//     if (
//         isPointerDown &&
//         mode === "draw" &&
//         dragStart &&
//         dragEnd
//     ) {
//         const left = Math.min(dragStart.x, dragEnd.x);
//         const top = Math.min(dragStart.y, dragEnd.y);

//         const width = Math.abs(dragEnd.x - dragStart.x);
//         const height = Math.abs(dragEnd.y - dragStart.y);

//         ctx.save();

//         ctx.strokeStyle = "#ff9f1c";
//         ctx.lineWidth = Math.max(2, canvas.width / 900);
//         ctx.setLineDash([8, 5]);

//         ctx.strokeRect(left, top, width, height);

//         ctx.fillStyle = "rgba(255, 159, 28, 0.12)";
//         ctx.fillRect(left, top, width, height);

//         ctx.restore();
//     }
// }

// /* -------------------- ROI CANVAS INTERACTIONS -------------------- */

// let interactionStart = null;
// let interactionRoi = null;
// let interactionOriginal = null;

// canvas.addEventListener("pointerdown", function (event) {
//     if (!referenceImage || !referenceImage.complete) return;

//     event.preventDefault();

//     const point = getCanvasPoint(event);

//     isPointerDown = true;
//     interactionStart = point;
//     dragStart = point;
//     dragEnd = point;

//     if (mode === "draw") {
//         interactionRoi = null;
//         interactionOriginal = null;
//         canvas.setPointerCapture(event.pointerId);
//         renderCanvas();
//         return;
//     }

//     const hit = hitTestRoi(point);

//     if (!hit) {
//         selectedRoi = null;
//         interactionRoi = null;
//         renderRoiList();
//         renderCanvas();
//         updateRoiActions();
//         return;
//     }

//     selectedRoi = hit;
//     interactionRoi = hit;
//     interactionOriginal = { ...rois[hit] };

//     canvas.setPointerCapture(event.pointerId);
//     renderRoiList();
//     renderCanvas();
//     updateRoiActions();
// });

// canvas.addEventListener("pointermove", function (event) {
//     if (!isPointerDown || !interactionStart) return;

//     const point = getCanvasPoint(event);
//     dragEnd = point;

//     if (mode === "draw") {
//         renderCanvas();
//         return;
//     }

//     if (!interactionRoi || !interactionOriginal) return;

//     const dx = point.x - interactionStart.x;
//     const dy = point.y - interactionStart.y;

//     const roi = rois[interactionRoi];

//     if (!roi) return;

//     const original = interactionOriginal;

//     if (isOnResizeHandle(interactionStart, original)) {
//         roi.width = Math.max(1, original.width + dx);
//         roi.height = Math.max(1, original.height + dy);
//     } else if (pointInRoi(interactionStart, original)) {
//         roi.x = Math.max(
//             0,
//             Math.min(
//                 canvas.width - original.width,
//                 original.x + dx
//             )
//         );

//         roi.y = Math.max(
//             0,
//             Math.min(
//                 canvas.height - original.height,
//                 original.y + dy
//             )
//         );
//     }

//     renderCanvas();
// });

// canvas.addEventListener("pointerup", async function (event) {
//     if (!isPointerDown) return;

//     const point = getCanvasPoint(event);

//     isPointerDown = false;

//     if (mode === "draw" && interactionStart) {
//         const x = Math.min(interactionStart.x, point.x);
//         const y = Math.min(interactionStart.y, point.y);
//         const width = Math.abs(point.x - interactionStart.x);
//         const height = Math.abs(point.y - interactionStart.y);

//         if (width >= 5 && height >= 5) {
//             const name = prompt("Enter a name for this ROI:");

//             if (name && name.trim()) {
//                 const roiName = name.trim();

//                 if (rois[roiName]) {
//                     alert("An ROI with this name already exists.");
//                 } else {
//                     rois[roiName] = {
//                         x: Math.round(x),
//                         y: Math.round(y),
//                         width: Math.round(width),
//                         height: Math.round(height)
//                     };

//                     selectedRoi = roiName;
//                     renderRoiList();
//                     updateRoiActions();
//                     updateSaveButton();
//                 }
//             }
//         }
//     }

//     interactionStart = null;
//     interactionRoi = null;
//     interactionOriginal = null;
//     dragStart = null;
//     dragEnd = null;

//     renderCanvas();
//     updateRoiActions();
//     updateSaveButton();
// });

// canvas.addEventListener("pointercancel", function () {
//     isPointerDown = false;
//     interactionStart = null;
//     interactionRoi = null;
//     interactionOriginal = null;
//     dragStart = null;
//     dragEnd = null;
//     renderCanvas();
// });


// // -------------------- ROI LIST --------------------

// function renderRoiList() {
//     roiList.replaceChildren();

//     const entries = Object.entries(rois);

//     roiCount.textContent =
//         `${entries.length} ROI${entries.length === 1 ? "" : "s"}`;

//     if (entries.length === 0) {
//         const empty = document.createElement("div");

//         empty.className = "empty-state";
//         empty.textContent =
//             "No ROIs yet. Click Draw ROI and drag on the image.";

//         roiList.appendChild(empty);
//     }

//     entries.forEach(([name, roi], index) => {
//         const item = document.createElement("div");

//         item.className = "roi-item";
//         item.classList.toggle("selected", name === selectedRoi);
//         item.tabIndex = 0;
//         item.setAttribute("role", "button");

//         const number = document.createElement("div");
//         number.className = "roi-number";
//         number.textContent = String(index + 1);

//         const details = document.createElement("div");
//         details.className = "roi-details";

//         const title = document.createElement("div");
//         title.className = "roi-name";
//         title.textContent = name;

//         const dimensions = document.createElement("div");
//         dimensions.className = "roi-dimensions";
//         dimensions.textContent =
//             `X: ${Math.round(roi.x)}, Y: ${Math.round(roi.y)}, ` +
//             `W: ${Math.round(roi.width)}, H: ${Math.round(roi.height)}`;

//         details.append(title, dimensions);
//         item.append(number, details);

//         function selectThisRoi() {
//             selectedRoi = name;

//             updateRoiActions();
//             renderRoiList();
//             renderCanvas();
//         }

//         item.addEventListener("click", selectThisRoi);

//         item.addEventListener("keydown", (event) => {
//             if (event.key === "Enter" || event.key === " ") {
//                 event.preventDefault();
//                 selectThisRoi();
//             }
//         });

//         roiList.appendChild(item);
//     });

//     updateRoiActions();
//     updateSaveButton();
//     updateInspectionButton();
// }


// // -------------------- LOAD EXISTING ROIS --------------------

// async function loadRois() {
//     try {
//         const response = await fetch("/api/rois");

//         if (!response.ok) {
//             throw new Error("Failed to load ROIs");
//         }

//         const data = await response.json();

//         rois = data.rois || data || {};
//         savedRoisSnapshot = JSON.stringify(rois);

//         selectedRoi = null;

//         renderRoiList();
//         renderCanvas();
//         updateSaveButton();
//         updateInspectionButton();
//     } catch (error) {
//         console.error("Error loading ROIs:", error);
//         showToast("Unable to load saved ROIs.", "error");
//     }
// }


// // -------------------- REFERENCE IMAGE --------------------

// referenceInput.addEventListener("change", async () => {
//     const file = referenceInput.files[0];

//     if (!file) {
//         return;
//     }

//     if (!file.type.startsWith("image/")) {
//         showToast("Please select a valid image file.", "error");
//         referenceInput.value = "";
//         return;
//     }

//     const formData = new FormData();
//     formData.append("image", file);

//     try {
//         showToast("Uploading reference image...");

//         const response = await fetch("/api/reference", {
//             method: "POST",
//             body: formData
//         });

//         const result = await response.json();

//         if (!response.ok) {
//             throw new Error(
//                 result.error || "Reference image upload failed"
//             );
//         }

//         await loadReferenceImage();

//         showToast("Reference image uploaded successfully.", "success");
//     } catch (error) {
//         console.error("Reference image upload error:", error);
//         showToast(error.message || "Failed to upload reference image.", "error");
//     } finally {
//         referenceInput.value = "";
//     }
// });


// async function loadReferenceImage() {
//     const result = await apiRequest("/api/reference");

//     if (!result.image_url) {
//         referenceImage = null;
//         throw new Error("No saved reference image was returned.");
//     }

//     const image = new Image();

//     await new Promise((resolve, reject) => {
//         image.onload = resolve;
//         image.onerror = () =>
//             reject(new Error("Failed to display the reference image."));

//         const separator = result.image_url.includes("?") ? "&" : "?";
//         image.src = `${result.image_url}${separator}t=${Date.now()}`;
//     });

//     referenceImage = image;

//     canvas.width = image.naturalWidth;
//     canvas.height = image.naturalHeight;

//     canvas.hidden = false;
//     canvasPlaceholder.hidden = true;

//     renderCanvas();
//     updateSaveButton();
//     updateInspectionButton();

//     return image;
// }


//  // -------------------- RENAME ROI --------------------

// renameRoiBtn.addEventListener("click", () => {
//     if (!selectedRoi || !rois[selectedRoi]) {
//         return;
//     }

//     const newName = prompt(
//         "Enter the new ROI name:",
//         selectedRoi
//     );

//     if (!newName || !newName.trim()) {
//         return;
//     }

//     const cleanedName = newName.trim();

//     if (
//         cleanedName !== selectedRoi &&
//         Object.prototype.hasOwnProperty.call(rois, cleanedName)
//     ) {
//         showToast("An ROI with that name already exists.", true);
//         return;
//     }

//     const roi = rois[selectedRoi];

//     delete rois[selectedRoi];
//     rois[cleanedName] = roi;
//     selectedRoi = cleanedName;

//     renderRoiList();
//     renderCanvas();
//     updateSaveButton();
//     updateInspectionButton();

//     showToast("ROI renamed. Click Save all ROIs.");
// });


// // -------------------- DELETE ROI --------------------

// deleteRoiBtn.addEventListener("click", () => {
//     if (!selectedRoi || !rois[selectedRoi]) {
//         return;
//     }

//     if (!confirm(`Delete ROI "${selectedRoi}"?`)) {
//         return;
//     }

//     delete rois[selectedRoi];
//     selectedRoi = null;

//     renderRoiList();
//     renderCanvas();
//     updateSaveButton();
//     updateInspectionButton();

//     showToast("ROI deleted from editor. Click Save all ROIs.");
// });


// // -------------------- SAVE ROIS --------------------

// saveRoisBtn.addEventListener("click", async () => {
//     saveRoisBtn.disabled = true;

//     try {
//         const data = await apiRequest("/api/rois", {
//             method: "POST",
//             headers: {
//                 "Content-Type": "application/json"
//             },
//             body: JSON.stringify(rois)
//         });

//         rois = {};

//         for (const [name, roi] of Object.entries(data.rois)) {
//             rois[name] = cloneRoi(roi);
//         }

//         savedRoisSnapshot = JSON.stringify(rois);

//         renderRoiList();
//         renderCanvas();

//         showToast("ROIs saved successfully to rois.json.");

//     } catch (error) {
//         showToast(error.message, true);

//     } finally {
//         updateSaveButton();
//         updateInspectionButton();
//     }
// });


// // -------------------- TEST IMAGE SELECTION --------------------

// testInput.addEventListener("change", async () => {
//     const file = testInput.files[0];

//     testInfo.textContent = file
//         ? `Selected: ${file.name} (${(file.size / (1024 * 1024)).toFixed(2)} MB)`
//         : "No test image selected.";

//     resultsSection.hidden = true;
//     inspectionError.hidden = true;

//     updateInspectionButton();

//     // Automatically inspect when a test image is selected.
//     if (file) {
//         await runInspection();
//     }
// });


// // -------------------- RUN INSPECTION --------------------

// async function runInspection() {
//     if (isInspecting) {
//         return;
//     }

//     const file = testInput.files[0];

//     if (!file) {
//         showToast("Choose a test image first.", true);
//         return;
//     }

//     if (!referenceImage) {
//         showToast("Upload or configure a reference image first.", true);
//         return;
//     }

//     if (hasUnsavedChanges()) {
//         showToast("Save your ROI changes before inspection.", true);
//         return;
//     }

//     if (Object.keys(rois).length === 0) {
//         showToast("Create and save at least one ROI before inspection.", true);
//         return;
//     }

//     const formData = new FormData();
//     formData.append("image", file);

//     isInspecting = true;
//     inspectBtn.disabled = true;
//     inspectBtn.textContent = "Inspecting...";

//     inspectionError.hidden = true;
//     resultsSection.hidden = true;

//     try {
//         const data = await apiRequest("/api/inspect", {
//             method: "POST",
//             body: formData
//         });

//         overallStatus.textContent = data.overall_status;
//         overallBadge.textContent = data.overall_status;

//         overallBadge.className =
//             "badge " +
//             (data.overall_status === "PASS" ? "pass" : "fail");

//         const passed = data.results.filter(
//             item => item.status === "PASS"
//         ).length;

//         const failed = data.results.filter(
//             item => item.status !== "PASS"
//         ).length;

//         resultSummaryText.textContent =
//             `${passed} ROI(s) passed · ${failed} ROI(s) failed or invalid.`;

//         resultsTable.replaceChildren();

//         data.results.forEach(item => {
//             const row = document.createElement("tr");

//             const nameCell = document.createElement("td");
//             nameCell.textContent = item.name;

//             const statusCell = document.createElement("td");
//             const status = document.createElement("span");

//             let statusClass = "fail";

//             if (item.status === "PASS") {
//                 statusClass = "pass";
//             } else if (item.status === "INVALID ROI") {
//                 statusClass = "invalid";
//             }

//             status.className = `status-pill ${statusClass}`;
//             status.textContent = item.status;
//             statusCell.appendChild(status);

//             const scoreCell = document.createElement("td");

//             scoreCell.textContent =
//                 item.score === null || item.score === undefined
//                     ? "—"
//                     : Number(item.score).toFixed(2);

//             const detailsCell = document.createElement("td");
//             detailsCell.textContent = item.message || "—";

//             row.append(
//                 nameCell,
//                 statusCell,
//                 scoreCell,
//                 detailsCell
//             );

//             resultsTable.appendChild(row);
//         });

//         const resultUrl =
//             `${data.annotated_image}?t=${Date.now()}`;

//         resultImage.src = resultUrl;
//         openResultLink.href = data.annotated_image;

//         resultsSection.hidden = false;

//         resultsSection.scrollIntoView({
//             behavior: "smooth",
//             block: "start"
//         });

//         showToast("Inspection completed successfully.");

//     } catch (error) {
//         inspectionError.textContent = error.message;
//         inspectionError.hidden = false;

//         showToast(error.message, true);

//     } finally {
//         isInspecting = false;
//         inspectBtn.textContent = "Run inspection";
//         updateInspectionButton();
//     }
// }


// // IMPORTANT:
// // Do not add a second inspectBtn click handler here.
// // Automatic inspection is triggered by the testInput change event.

// // -------------------- UNSAVED CHANGES WARNING --------------------

// window.addEventListener("beforeunload", event => {
//     if (hasUnsavedChanges()) {
//         event.preventDefault();
//         event.returnValue = "";
//     }
// });


// // -------------------- MAIN TAB NAVIGATION --------------------

// function setActiveTab(tabName) {
//     const showInspection = tabName === "inspection";

//     inspectionPage.hidden = !showInspection;
//     configurationPage.hidden = showInspection;

//     inspectionTab.classList.toggle("active", showInspection);
//     configurationTab.classList.toggle("active", !showInspection);

//     inspectionTab.setAttribute(
//         "aria-selected",
//         String(showInspection)
//     );

//     configurationTab.setAttribute(
//         "aria-selected",
//         String(!showInspection)
//     );

//     // Repaint the canvas after the configuration tab becomes visible.
//     if (!showInspection) {
//         renderCanvas();
//     }
// }

// inspectionTab.addEventListener("click", () => {
//     setActiveTab("inspection");
// });

// configurationTab.addEventListener("click", () => {
//     setActiveTab("configuration");
// });


// // -------------------- LOAD SAVED REFERENCE IMAGE --------------------

// async function loadSavedReference() {
//     referenceBadge.textContent = "Loading reference...";
//     referenceBadge.className = "badge neutral";

//     try {
//         await loadReferenceImage();

//         if (!referenceImage || !referenceImage.complete ||
//             referenceImage.naturalWidth === 0) {
//             throw new Error("Reference image could not be loaded.");
//         }

//         referenceBadge.textContent = "Configured";
//         referenceInfo.textContent =
//             `Saved reference loaded: ${referenceImage.naturalWidth} × ` +
//             `${referenceImage.naturalHeight} pixels.`;

//         canvas.hidden = false;
//         canvasPlaceholder.hidden = true;

//         renderCanvas();
//         updateSaveButton();
//         updateInspectionButton();

//         return true;
//     } catch (error) {
//         console.error("Reference initialization failed:", error);

//         referenceImage = null;

//         referenceBadge.textContent = "Not configured";
//         referenceBadge.className = "badge neutral";

//         referenceInfo.textContent =
//             "Unable to load the saved reference image. Check the backend response.";

//         canvas.hidden = true;
//         canvasPlaceholder.hidden = false;

//         updateSaveButton();
//         updateInspectionButton();

//         return false;
//     }
// }



// // -------------------- INITIALIZE APPLICATION --------------------

// async function initialize() {
//     setMode("select");
//     setActiveTab("inspection");

//     await loadSavedReference();
//     await loadRois();

//     updateSaveButton();
//     updateInspectionButton();

//     console.log("PCB Vision frontend initialized.");
// }

// initialize();




 // -------------------- DOM ELEMENTS --------------------

const referenceInput = document.getElementById("referenceInput");
const uploadReferenceBtn = document.getElementById("uploadReferenceBtn");
const referenceBadge = document.getElementById("referenceBadge");
const referenceInfo = document.getElementById("referenceInfo");

const selectInspectionRoisTab = document.getElementById("selectInspectionRoisTab");
const manageRoisTab = document.getElementById("manageRoisTab");

const selectInspectionRoisPane = document.getElementById("selectInspectionRoisPane");
const manageRoisPane = document.getElementById("manageRoisPane");

const canvas = document.getElementById("roiCanvas");
const ctx = canvas.getContext("2d");
const canvasPlaceholder = document.getElementById("canvasPlaceholder");

const activateInspectionRoisBtn = document.getElementById(
    "activateInspectionRoisBtn"
);

const deactivateInspectionRoisBtn = document.getElementById(
    "deactivateInspectionRoisBtn"
);

// Inspection ROI selection elements
const roiSelectionSection =
    document.getElementById("roiSelectionSection");

const inspectionRoiCanvas =
    document.getElementById("inspectionRoiCanvas");

const inspectionRoiCtx = inspectionRoiCanvas.getContext("2d");

const inspectionRoiPlaceholder =
    document.getElementById("inspectionRoiPlaceholder");

const selectedRoiCount =
    document.getElementById("selectedRoiCount");

const selectAllInspectionRoisBtn =
    document.getElementById("selectAllInspectionRoisBtn");

const clearInspectionRoisBtn =
    document.getElementById("clearInspectionRoisBtn");

const inspectionRoiHint =
    document.getElementById("inspectionRoiHint");

const roiList = document.getElementById("roiList");
const roiCount = document.getElementById("roiCount");

const drawModeBtn = document.getElementById("drawModeBtn");
const selectModeBtn = document.getElementById("selectModeBtn");
const cancelSelectionBtn = document.getElementById("cancelSelectionBtn");

drawModeBtn.addEventListener("click", () => {
    setMode("draw");
});

selectModeBtn.addEventListener("click", () => {
    setMode("select");
});

const renameRoiBtn = document.getElementById("renameRoiBtn");
const deleteRoiBtn = document.getElementById("deleteRoiBtn");
const saveRoisBtn = document.getElementById("saveRoisBtn");

const testInput = document.getElementById("testInput");
const testInfo = document.getElementById("testInfo");
const inspectBtn = document.getElementById("inspectBtn");
// const inspectBtn = {
//     disabled: false,
//     textContent: "Run inspection"
// };

const inspectionError = document.getElementById("inspectionError");
const resultsSection = document.getElementById("resultsSection");
const resultsTable = document.getElementById("resultsTable");

const overallStatus = document.getElementById("overallStatus");
const overallBadge = document.getElementById("overallBadge");
const resultSummaryText = document.getElementById("resultSummaryText");

const resultImage = document.getElementById("resultImage");
const openResultLink = document.getElementById("openResultLink");

const toastElement = document.getElementById("toast");
const editorHint = document.getElementById("editorHint");

const inspectionTab = document.getElementById("inspectionTab");
const configurationTab = document.getElementById("configurationTab");
const inspectionPage = document.getElementById("inspectionPage");
const configurationPage = document.getElementById("configurationPage");


// -------------------- APPLICATION STATE --------------------

let rois = {};
let savedRoisSnapshot = "{}";

let selectedRoi = null;
let mode = "select";

let referenceImage = null;

const selectedInspectionRois = new Set();
const activeInspectionRois = new Set();

let isPointerDown = false;
let dragStart = null;
let dragEnd = null;
let dragAction = null;

let toastTimer = null;
let isInspecting = false;

const MIN_ROI_SIZE = 5;
const HANDLE_SIZE = 14;


// -------------------- GENERAL UTILITIES --------------------

function showToast(message, isError = false) {
    toastElement.textContent = message;

    toastElement.classList.toggle("error", isError);
    toastElement.classList.add("show");

    clearTimeout(toastTimer);

    toastTimer = setTimeout(() => {
        toastElement.classList.remove("show");
    }, 3000);
}


async function apiRequest(url, options = {}) {
    const response = await fetch(url, options);

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.error || "The request failed.");
    }

    return data;
}


function cloneRoi(roi) {
    return {
        x: Number(roi.x),
        y: Number(roi.y),
        width: Number(roi.width),
        height: Number(roi.height)
    };
}


function hasUnsavedChanges() {
    return JSON.stringify(rois) !== savedRoisSnapshot;
}


function updateSaveButton() {
    const changed = hasUnsavedChanges();

    saveRoisBtn.disabled = !referenceImage || !changed;

    saveRoisBtn.textContent = changed
        ? "Save all ROIs *"
        : "Save all ROIs";
}

// function updateInspectionButton() {
//     if (!inspectBtn) return;

//     inspectBtn.disabled =
//         isInspecting ||
//         !referenceImage ||
//         !testInput.files.length ||
//         Object.keys(rois).length === 0 ||
//         selectedInspectionRois.size === 0 ||
//         hasUnsavedChanges();

//     inspectBtn.textContent = isInspecting
//         ? "Inspecting..."
//         : "Inspect Selected ROIs";

//     if (selectedRoiCount) {
//         selectedRoiCount.textContent =
//             `${selectedInspectionRois.size} selected`;
//     }
//     activateInspectionRoisBtn.disabled = selectedInspectionRois.size === 0;
//     activateInspectionRoisBtn.textContent =
//     `Activate Selected ROIs (${selectedInspectionRois.size})`;
// }


function updateInspectionButton() {
    if (!inspectBtn) return;

    inspectBtn.disabled =
        isInspecting ||
        !referenceImage ||
        !testInput.files.length ||
        Object.keys(rois).length === 0 ||
        activeInspectionRois.size === 0 ||
        hasUnsavedChanges();

    inspectBtn.textContent = isInspecting
        ? "Inspecting..."
        : "Inspect Selected ROIs";

    if (selectedRoiCount) {
        selectedRoiCount.textContent =
            `${selectedInspectionRois.size} selected`;
    }

    if (activateInspectionRoisBtn) {
        activateInspectionRoisBtn.disabled =
            selectedInspectionRois.size === 0;

        activateInspectionRoisBtn.textContent =
            `Activate Selected ROIs (${selectedInspectionRois.size})`;
    }

    if (deactivateInspectionRoisBtn) {
        deactivateInspectionRoisBtn.disabled =
            activeInspectionRois.size === 0;
    }
}




function updateRoiActions() {
    const hasSelection =
        selectedRoi !== null &&
        Object.prototype.hasOwnProperty.call(rois, selectedRoi);

    renameRoiBtn.disabled = !hasSelection;
    deleteRoiBtn.disabled = !hasSelection;
}


// -------------------- EDITOR MODE --------------------

function setMode(nextMode) {
    mode = nextMode;
    console.log("ROI editor mode:", mode);

    drawModeBtn.classList.toggle("primary", mode === "draw");
    drawModeBtn.classList.toggle("secondary", mode !== "draw");

    selectModeBtn.classList.toggle("primary", mode === "select");
    selectModeBtn.classList.toggle("secondary", mode !== "select");

    canvas.classList.toggle("select-mode", mode === "select");

    if (mode === "draw") {
        editorHint.textContent =
            "Draw mode: click and drag on the image. Release the mouse to name your new ROI.";
        canvas.style.cursor = "crosshair";
    } else {
        editorHint.textContent =
            "Select mode: click an ROI to select it. Drag inside to move it, or drag the bottom-right handle to resize it.";
        canvas.style.cursor = "default";
    }
}


// -------------------- CANVAS COORDINATES --------------------

// function getCanvasPoint(event) {
//     const rect = canvas.getBoundingClientRect();

//     if (!rect.width || !rect.height) {
//         return { x: 0, y: 0 };
//     }

//     return {
//         x: Math.max(
//             0,
//             Math.min(
//                 canvas.width,
//                 (event.clientX - rect.left) * canvas.width / rect.width
//             )
//         ),
//         y: Math.max(
//             0,
//             Math.min(
//                 canvas.height,
//                 (event.clientY - rect.top) * canvas.height / rect.height
//             )
//         )
//     };
// }


function getCanvasPoint(event) {
    const rect = canvas.getBoundingClientRect();

    if (!rect.width || !rect.height || !canvas.width || !canvas.height) {
        return { x: 0, y: 0 };
    }

    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;

    return {
        x: Math.max(
            0,
            Math.min(
                canvas.width,
                (event.clientX - rect.left) * scaleX
            )
        ),
        y: Math.max(
            0,
            Math.min(
                canvas.height,
                (event.clientY - rect.top) * scaleY
            )
        )
    };
}



function pointInRoi(point, roi) {
    return (
        point.x >= roi.x &&
        point.x <= roi.x + roi.width &&
        point.y >= roi.y &&
        point.y <= roi.y + roi.height
    );
}


function isOnResizeHandle(point, roi) {
    const handleSize = Math.max(
        HANDLE_SIZE,
        canvas.width / 100
    );

    const handleX = roi.x + roi.width;
    const handleY = roi.y + roi.height;

    return (
        Math.abs(point.x - handleX) <= handleSize &&
        Math.abs(point.y - handleY) <= handleSize
    );
}


function hitTestRoi(point) {
    if (
        selectedRoi &&
        rois[selectedRoi] &&
        pointInRoi(point, rois[selectedRoi])
    ) {
        return selectedRoi;
    }

    const names = Object.keys(rois);

    for (let i = names.length - 1; i >= 0; i--) {
        const name = names[i];

        if (pointInRoi(point, rois[name])) {
            return name;
        }
    }

    return null;
}


// -------------------- DRAW CANVAS --------------------

function renderCanvas() {
    if (!referenceImage || !referenceImage.complete) {
        return;
    }

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    ctx.drawImage(
        referenceImage,
        0,
        0,
        canvas.width,
        canvas.height
    );

    for (const [name, roi] of Object.entries(rois)) {
        const selected = name === selectedRoi;
        const color = selected ? "#315efb" : "#16a36a";

        ctx.save();

        ctx.lineWidth = Math.max(2, canvas.width / 900);
        ctx.strokeStyle = color;

        if (selected) {
            ctx.fillStyle = "rgba(49, 94, 251, 0.12)";
            ctx.fillRect(
                roi.x,
                roi.y,
                roi.width,
                roi.height
            );
        }

        ctx.strokeRect(
            roi.x,
            roi.y,
            roi.width,
            roi.height
        );

        if (selected) {
            const handleSize = Math.max(10, canvas.width / 100);

            ctx.fillStyle = "#ffffff";
            ctx.fillRect(
                roi.x + roi.width - handleSize / 2,
                roi.y + roi.height - handleSize / 2,
                handleSize,
                handleSize
            );

            ctx.strokeStyle = color;
            ctx.lineWidth = 2;

            ctx.strokeRect(
                roi.x + roi.width - handleSize / 2,
                roi.y + roi.height - handleSize / 2,
                handleSize,
                handleSize
            );
        }

        const fontSize = Math.max(12, canvas.width / 100);

        ctx.font = `bold ${fontSize}px Arial`;

        const labelWidth = ctx.measureText(name).width + 12;
        const labelHeight = fontSize + 10;

        const labelY = Math.max(
            0,
            roi.y - labelHeight
        );

        ctx.fillStyle = color;

        ctx.fillRect(
            roi.x,
            labelY,
            labelWidth,
            labelHeight
        );

        ctx.fillStyle = "#ffffff";

        ctx.fillText(
            name,
            roi.x + 6,
            labelY + fontSize + 1
        );

        ctx.restore();
    }

    if (
        isPointerDown &&
        mode === "draw" &&
        dragStart &&
        dragEnd
    ) {
        const left = Math.min(dragStart.x, dragEnd.x);
        const top = Math.min(dragStart.y, dragEnd.y);

        const width = Math.abs(dragEnd.x - dragStart.x);
        const height = Math.abs(dragEnd.y - dragStart.y);

        ctx.save();

        ctx.strokeStyle = "#ff9f1c";
        ctx.lineWidth = Math.max(2, canvas.width / 900);
        ctx.setLineDash([8, 5]);

        ctx.strokeRect(left, top, width, height);

        ctx.fillStyle = "rgba(255, 159, 28, 0.12)";
        ctx.fillRect(left, top, width, height);

        ctx.restore();
    }
}


function renderInspectionRoiCanvas() {
    if (!inspectionRoiCanvas || !inspectionRoiCtx) return;

    if (
        !referenceImage ||
        !referenceImage.complete ||
        !referenceImage.naturalWidth
    ) {
        inspectionRoiCanvas.hidden = true;

        if (inspectionRoiPlaceholder) {
            inspectionRoiPlaceholder.hidden = false;
        }

        return;
    }

    inspectionRoiCanvas.width = referenceImage.naturalWidth;
    inspectionRoiCanvas.height = referenceImage.naturalHeight;

    inspectionRoiCtx.clearRect(
        0,
        0,
        inspectionRoiCanvas.width,
        inspectionRoiCanvas.height
    );

    inspectionRoiCtx.drawImage(
        referenceImage,
        0,
        0,
        inspectionRoiCanvas.width,
        inspectionRoiCanvas.height
    );

    for (const [name, roi] of Object.entries(rois)) {
        // const selected = selectedInspectionRois.has(name);
        // const color = selected ? "#315efb" : "#16a36a";

        const selected = selectedInspectionRois.has(name);
        const activated = activeInspectionRois.has(name);

        const color = activated
            ? "#16a36a"
            : selected
                ? "#315efb"
                : "#94a3b8";

        inspectionRoiCtx.save();
        inspectionRoiCtx.lineWidth = Math.max(
            2,
            inspectionRoiCanvas.width / 900
        );
        inspectionRoiCtx.strokeStyle = color;

        if (selected) {
            inspectionRoiCtx.fillStyle = "rgba(49, 94, 251, 0.20)";
            inspectionRoiCtx.fillRect(
                roi.x,
                roi.y,
                roi.width,
                roi.height
            );
        }

        inspectionRoiCtx.strokeRect(
            roi.x,
            roi.y,
            roi.width,
            roi.height
        );

        const fontSize = Math.max(12, inspectionRoiCanvas.width / 100);
        inspectionRoiCtx.font = `bold ${fontSize}px Arial`;

        // const label = `${selected ? "✓ " : ""}${name}`;
        const label = activated
            ? `✓ ACTIVE: ${name}`
            : selected
                ? `SELECTED: ${name}`
                : name;
        const labelWidth =
            inspectionRoiCtx.measureText(label).width + 12;
        const labelHeight = fontSize + 10;
        const labelY = Math.max(0, roi.y - labelHeight);

        inspectionRoiCtx.fillStyle = color;
        inspectionRoiCtx.fillRect(
            roi.x,
            labelY,
            labelWidth,
            labelHeight
        );

        inspectionRoiCtx.fillStyle = "#ffffff";
        inspectionRoiCtx.fillText(
            label,
            roi.x + 6,
            labelY + fontSize + 1
        );

        inspectionRoiCtx.restore();
    }

    inspectionRoiCanvas.hidden = false;

    if (inspectionRoiPlaceholder) {
        inspectionRoiPlaceholder.hidden = true;
    }

    if (roiSelectionSection) {
        roiSelectionSection.hidden = false;
    }

    // if (inspectionRoiHint) {
    //     inspectionRoiHint.textContent =
    //         "Click an ROI to select or deselect it. Blue indicates selected; green indicates not selected.";
    // }
    if (inspectionRoiHint) {
        inspectionRoiHint.textContent =
            "Click ROIs to select them, then click 'Activate Selected ROIs' to confirm which ROIs will be inspected. Blue indicates selected; green indicates not selected.";
    }

    if (selectedRoiCount) {
        selectedRoiCount.textContent =
            `${selectedInspectionRois.size} selected`;
    }
}


inspectionRoiCanvas.addEventListener("click", (event) => {
    if (!referenceImage || !referenceImage.complete) return;

    const rect = inspectionRoiCanvas.getBoundingClientRect();

    if (!rect.width || !rect.height) return;

    const point = {
        x:
            (event.clientX - rect.left) *
            inspectionRoiCanvas.width / rect.width,
        y:
            (event.clientY - rect.top) *
            inspectionRoiCanvas.height / rect.height
    };

    const names = Object.keys(rois);
    let hit = null;

    // Check the ROIs from last to first.
    for (let i = names.length - 1; i >= 0; i--) {
        const name = names[i];

        if (pointInRoi(point, rois[name])) {
            hit = name;
            break;
        }
    }

    if (!hit) return;

    if (selectedInspectionRois.has(hit)) {
        selectedInspectionRois.delete(hit);
    } else {
        selectedInspectionRois.add(hit);
    }

    renderInspectionRoiCanvas();
    updateInspectionButton();
});

selectAllInspectionRoisBtn.addEventListener("click", () => {
    Object.keys(rois).forEach(name => {
        selectedInspectionRois.add(name);
    });

    renderInspectionRoiCanvas();
    updateInspectionButton();
});

clearInspectionRoisBtn.addEventListener("click", () => {
    selectedInspectionRois.clear();

    renderInspectionRoiCanvas();
    updateInspectionButton();
});


/* -------------------- ROI CANVAS INTERACTIONS -------------------- */

let interactionStart = null;
let interactionRoi = null;
let interactionOriginal = null;

canvas.addEventListener("pointerdown", function (event) {
    if (!referenceImage || !referenceImage.complete) return;

    event.preventDefault();

    const point = getCanvasPoint(event);

    isPointerDown = true;
    interactionStart = point;
    dragStart = point;
    dragEnd = point;

    if (mode === "draw") {
        interactionRoi = null;
        interactionOriginal = null;
        canvas.setPointerCapture(event.pointerId);
        renderCanvas();
        return;
    }

    const hit = hitTestRoi(point);

    if (!hit) {
        selectedRoi = null;
        interactionRoi = null;
        renderRoiList();
        renderCanvas();
        updateRoiActions();
        return;
    }

    selectedRoi = hit;
    interactionRoi = hit;
    interactionOriginal = { ...rois[hit] };

    canvas.setPointerCapture(event.pointerId);
    renderRoiList();
    renderCanvas();
    updateRoiActions();
});

canvas.addEventListener("pointermove", function (event) {
    if (!isPointerDown || !interactionStart) return;

    const point = getCanvasPoint(event);
    dragEnd = point;

    if (mode === "draw") {
        renderCanvas();
        return;
    }

    if (!interactionRoi || !interactionOriginal) return;

    const dx = point.x - interactionStart.x;
    const dy = point.y - interactionStart.y;

    const roi = rois[interactionRoi];

    if (!roi) return;

    const original = interactionOriginal;

    if (isOnResizeHandle(interactionStart, original)) {
        roi.width = Math.max(1, original.width + dx);
        roi.height = Math.max(1, original.height + dy);
    } else if (pointInRoi(interactionStart, original)) {
        roi.x = Math.max(
            0,
            Math.min(
                canvas.width - original.width,
                original.x + dx
            )
        );

        roi.y = Math.max(
            0,
            Math.min(
                canvas.height - original.height,
                original.y + dy
            )
        );
    }

    renderCanvas();
});

canvas.addEventListener("pointerup", async function (event) {
    if (!isPointerDown) return;

    const point = getCanvasPoint(event);

    isPointerDown = false;

    if (mode === "draw" && interactionStart) {
        const x = Math.min(interactionStart.x, point.x);
        const y = Math.min(interactionStart.y, point.y);
        const width = Math.abs(point.x - interactionStart.x);
        const height = Math.abs(point.y - interactionStart.y);

        if (width >= 5 && height >= 5) {
            const name = prompt("Enter a name for this ROI:");

            if (name && name.trim()) {
                const roiName = name.trim();

                if (rois[roiName]) {
                    alert("An ROI with this name already exists.");
                } else {
                    rois[roiName] = {
                        x: Math.round(x),
                        y: Math.round(y),
                        width: Math.round(width),
                        height: Math.round(height)
                    };

                    selectedRoi = roiName;
                    renderRoiList();
                    updateRoiActions();
                    updateSaveButton();
                }
            }
        }
    }

    interactionStart = null;
    interactionRoi = null;
    interactionOriginal = null;
    dragStart = null;
    dragEnd = null;

    renderCanvas();
    updateRoiActions();
    updateSaveButton();
});

canvas.addEventListener("pointercancel", function () {
    isPointerDown = false;
    interactionStart = null;
    interactionRoi = null;
    interactionOriginal = null;
    dragStart = null;
    dragEnd = null;
    renderCanvas();
});


// -------------------- ROI LIST --------------------

function renderRoiList() {
    roiList.replaceChildren();

    const entries = Object.entries(rois);

    roiCount.textContent =
        `${entries.length} ROI${entries.length === 1 ? "" : "s"}`;

    if (entries.length === 0) {
        const empty = document.createElement("div");

        empty.className = "empty-state";
        empty.textContent =
            "No ROIs yet. Click Draw ROI and drag on the image.";

        roiList.appendChild(empty);
    }

    entries.forEach(([name, roi], index) => {
        const item = document.createElement("div");

        item.className = "roi-item";
        item.classList.toggle("selected", name === selectedRoi);
        item.tabIndex = 0;
        item.setAttribute("role", "button");

        const number = document.createElement("div");
        number.className = "roi-number";
        number.textContent = String(index + 1);

        const details = document.createElement("div");
        details.className = "roi-details";

        const title = document.createElement("div");
        title.className = "roi-name";
        title.textContent = name;

        const dimensions = document.createElement("div");
        dimensions.className = "roi-dimensions";
        dimensions.textContent =
            `X: ${Math.round(roi.x)}, Y: ${Math.round(roi.y)}, ` +
            `W: ${Math.round(roi.width)}, H: ${Math.round(roi.height)}`;

        details.append(title, dimensions);
        item.append(number, details);

        function selectThisRoi() {
            selectedRoi = name;

            updateRoiActions();
            renderRoiList();
            renderCanvas();
        }

        item.addEventListener("click", selectThisRoi);

        item.addEventListener("keydown", (event) => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                selectThisRoi();
            }
        });

        roiList.appendChild(item);
    });

    // updateRoiActions();
    // updateSaveButton();
    // updateInspectionButton();
    
    for (const name of selectedInspectionRois) {
        if (!Object.prototype.hasOwnProperty.call(rois, name)) {
            selectedInspectionRois.delete(name);
        }
    }

    updateRoiActions();
    updateSaveButton();
    renderInspectionRoiCanvas();
    updateInspectionButton();

}


// -------------------- LOAD EXISTING ROIS --------------------

async function loadRois() {
    try {
        const response = await fetch("/api/rois");

        if (!response.ok) {
            throw new Error("Failed to load ROIs");
        }

        const data = await response.json();

        rois = data.rois || data || {};
        savedRoisSnapshot = JSON.stringify(rois);

        selectedRoi = null;

        renderRoiList();
        renderCanvas();
        updateSaveButton();
        updateInspectionButton();
    } catch (error) {
        console.error("Error loading ROIs:", error);
        showToast("Unable to load saved ROIs.", "error");
    }
}


// -------------------- REFERENCE IMAGE --------------------

referenceInput.addEventListener("change", async () => {
    const file = referenceInput.files[0];

    if (!file) {
        return;
    }

    if (!file.type.startsWith("image/")) {
        showToast("Please select a valid image file.", "error");
        referenceInput.value = "";
        return;
    }

    const formData = new FormData();
    formData.append("reference", file);

    try {
        showToast("Uploading reference image...");

        const response = await fetch("/api/reference", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error || "Reference image upload failed"
            );
        }

        await loadReferenceImage();

        showToast("Reference image uploaded successfully.", "success");
    } catch (error) {
        console.error("Reference image upload error:", error);
        showToast(error.message || "Failed to upload reference image.", "error");
    } finally {
        referenceInput.value = "";
    }
});


async function loadReferenceImage() {
    const result = await apiRequest("/api/reference");

    if (!result.image_url) {
        referenceImage = null;
        throw new Error("No saved reference image was returned.");
    }

    const image = new Image();

    await new Promise((resolve, reject) => {
        image.onload = resolve;
        image.onerror = () =>
            reject(new Error("Failed to display the reference image."));

        const separator = result.image_url.includes("?") ? "&" : "?";
        image.src = `${result.image_url}${separator}t=${Date.now()}`;
    });

    referenceImage = image;

    canvas.width = image.naturalWidth;
    canvas.height = image.naturalHeight;

    canvas.hidden = false;
    canvasPlaceholder.hidden = true;

    renderCanvas();
    renderInspectionRoiCanvas();
    updateSaveButton();
    updateInspectionButton();

    return image;
}


 // -------------------- RENAME ROI --------------------

renameRoiBtn.addEventListener("click", () => {
    if (!selectedRoi || !rois[selectedRoi]) {
        return;
    }

    const newName = prompt(
        "Enter the new ROI name:",
        selectedRoi
    );

    if (!newName || !newName.trim()) {
        return;
    }

    const cleanedName = newName.trim();

    if (
        cleanedName !== selectedRoi &&
        Object.prototype.hasOwnProperty.call(rois, cleanedName)
    ) {
        showToast("An ROI with that name already exists.", true);
        return;
    }

    const roi = rois[selectedRoi];

    delete rois[selectedRoi];
    rois[cleanedName] = roi;
    selectedRoi = cleanedName;

    renderRoiList();
    renderCanvas();
    updateSaveButton();
    updateInspectionButton();

    showToast("ROI renamed. Click Save all ROIs.");
});


// -------------------- DELETE ROI --------------------

deleteRoiBtn.addEventListener("click", () => {
    if (!selectedRoi || !rois[selectedRoi]) {
        return;
    }

    if (!confirm(`Delete ROI "${selectedRoi}"?`)) {
        return;
    }

    delete rois[selectedRoi];
    selectedRoi = null;

    renderRoiList();
    renderCanvas();
    updateSaveButton();
    updateInspectionButton();

    showToast("ROI deleted from editor. Click Save all ROIs.");
});


// -------------------- SAVE ROIS --------------------

saveRoisBtn.addEventListener("click", async () => {
    saveRoisBtn.disabled = true;

    try {
        const data = await apiRequest("/api/rois", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(rois)
        });

        rois = {};

        for (const [name, roi] of Object.entries(data.rois)) {
            rois[name] = cloneRoi(roi);
        }

        savedRoisSnapshot = JSON.stringify(rois);

        renderRoiList();
        renderCanvas();

        showToast("ROIs saved successfully to rois.json.");

    } catch (error) {
        showToast(error.message, true);

    } finally {
        updateSaveButton();
        updateInspectionButton();
    }
});


// -------------------- TEST IMAGE SELECTION --------------------

// testInput.addEventListener("change", async () => {
//     const file = testInput.files[0];

//     testInfo.textContent = file
//         ? `Selected: ${file.name} (${(file.size / (1024 * 1024)).toFixed(2)} MB)`
//         : "No test image selected.";

//     resultsSection.hidden = true;
//     inspectionError.hidden = true;

//     updateInspectionButton();

//     // Automatically inspect when a test image is selected.
//     if (file) {
//         await runInspection();
//     }
// });



testInput.addEventListener("change", () => {
    const file = testInput.files[0];

    testInfo.textContent = file
        ? `Selected: ${file.name} (${(file.size / (1024 * 1024)).toFixed(2)} MB)`
        : "No test image selected.";

    resultsSection.hidden = true;
    inspectionError.hidden = true;

    updateInspectionButton();
});



// -------------------- RUN INSPECTION --------------------

async function runInspection() {
    if (isInspecting) {
        return;
    }

    const file = testInput.files[0];

    if (!file) {
        showToast("Choose a test image first.", true);
        return;
    }

    if (!referenceImage) {
        showToast("Upload or configure a reference image first.", true);
        return;
    }

    if (hasUnsavedChanges()) {
        showToast("Save your ROI changes before inspection.", true);
        return;
    }

    if (Object.keys(rois).length === 0) {
        showToast("Create and save at least one ROI before inspection.", true);
        return;
    }
    
    if (selectedInspectionRois.size === 0) {
        showToast("Select at least one ROI for inspection.", true);
        return;
    }


    const formData = new FormData();
    formData.append("image", file);
    // formData.append(
    //     "selected_rois",
    //     JSON.stringify([...selectedInspectionRois])
    // );
    formData.append(
        "selected_rois",
        JSON.stringify([...activeInspectionRois])
    );

    isInspecting = true;
    inspectBtn.disabled = true;
    inspectBtn.textContent = "Inspecting...";

    inspectionError.hidden = true;
    resultsSection.hidden = true;

    try {
        const data = await apiRequest("/api/inspect", {
            method: "POST",
            body: formData
        });

        overallStatus.textContent = data.overall_status;
        overallBadge.textContent = data.overall_status;

        overallBadge.className =
            "badge " +
            (data.overall_status === "PASS" ? "pass" : "fail");

        const passed = data.results.filter(
            item => item.status === "PASS"
        ).length;

        const failed = data.results.filter(
            item => item.status !== "PASS"
        ).length;

        resultSummaryText.textContent =
            `${passed} ROI(s) passed · ${failed} ROI(s) failed or invalid.`;

        resultsTable.replaceChildren();

        data.results.forEach(item => {
            const row = document.createElement("tr");

            const nameCell = document.createElement("td");
            nameCell.textContent = item.name;

            const statusCell = document.createElement("td");
            const status = document.createElement("span");

            let statusClass = "fail";

            if (item.status === "PASS") {
                statusClass = "pass";
            } else if (item.status === "INVALID ROI") {
                statusClass = "invalid";
            }

            status.className = `status-pill ${statusClass}`;
            status.textContent = item.status;
            statusCell.appendChild(status);

            const scoreCell = document.createElement("td");

            scoreCell.textContent =
                item.score === null || item.score === undefined
                    ? "—"
                    : Number(item.score).toFixed(2);

            const detailsCell = document.createElement("td");
            detailsCell.textContent = item.message || "—";

            row.append(
                nameCell,
                statusCell,
                scoreCell,
                detailsCell
            );

            resultsTable.appendChild(row);
        });

        const resultUrl =
            `${data.annotated_image}?t=${Date.now()}`;

        resultImage.src = resultUrl;
        openResultLink.href = data.annotated_image;

        resultsSection.hidden = false;

        resultsSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

        showToast("Inspection completed successfully.");

    } catch (error) {
        inspectionError.textContent = error.message;
        inspectionError.hidden = false;

        showToast(error.message, true);

    } finally {
        isInspecting = false;
        updateInspectionButton();
    }
}


// IMPORTANT:
inspectBtn.addEventListener("click", runInspection);
// Automatic inspection is triggered by the testInput change event.

// -------------------- UNSAVED CHANGES WARNING --------------------

window.addEventListener("beforeunload", event => {
    if (hasUnsavedChanges()) {
        event.preventDefault();
        event.returnValue = "";
    }
});


// -------------------- MAIN TAB NAVIGATION --------------------

function setActiveTab(tabName) {
    const showInspection = tabName === "inspection";

    inspectionPage.hidden = !showInspection;
    configurationPage.hidden = showInspection;

    inspectionTab.classList.toggle("active", showInspection);
    configurationTab.classList.toggle("active", !showInspection);

    inspectionTab.setAttribute(
        "aria-selected",
        String(showInspection)
    );

    configurationTab.setAttribute(
        "aria-selected",
        String(!showInspection)
    );

    // Repaint the canvas after the configuration tab becomes visible.
    if (!showInspection) {
        renderCanvas();
    }
}

inspectionTab.addEventListener("click", () => {
    setActiveTab("inspection");
});

configurationTab.addEventListener("click", () => {
    setActiveTab("configuration");
});


// -------------------- LOAD SAVED REFERENCE IMAGE --------------------

async function loadSavedReference() {
    referenceBadge.textContent = "Loading reference...";
    referenceBadge.className = "badge neutral";

    try {
        await loadReferenceImage();

        if (!referenceImage || !referenceImage.complete ||
            referenceImage.naturalWidth === 0) {
            throw new Error("Reference image could not be loaded.");
        }

        referenceBadge.textContent = "Configured";
        referenceInfo.textContent =
            `Saved reference loaded: ${referenceImage.naturalWidth} × ` +
            `${referenceImage.naturalHeight} pixels.`;

        canvas.hidden = false;
        canvasPlaceholder.hidden = true;

        renderCanvas();
        updateSaveButton();
        updateInspectionButton();

        return true;
    } catch (error) {
        console.error("Reference initialization failed:", error);

        referenceImage = null;

        referenceBadge.textContent = "Not configured";
        referenceBadge.className = "badge neutral";

        referenceInfo.textContent =
            "Unable to load the saved reference image. Check the backend response.";

        canvas.hidden = true;
        canvasPlaceholder.hidden = false;

        updateSaveButton();
        updateInspectionButton();

        return false;
    }
}



function switchConfigurationSubtab(tab) {
    const showInspectionRois = tab === "inspection";

    selectInspectionRoisPane.hidden = !showInspectionRois;
    manageRoisPane.hidden = showInspectionRois;

    selectInspectionRoisTab.classList.toggle("active", showInspectionRois);
    manageRoisTab.classList.toggle("active", !showInspectionRois);

    selectInspectionRoisTab.setAttribute(
        "aria-selected",
        String(showInspectionRois)
    );

    manageRoisTab.setAttribute(
        "aria-selected",
        String(!showInspectionRois)
    );
}


selectInspectionRoisTab.addEventListener("click", () => {
    switchConfigurationSubtab("inspection");
});

manageRoisTab.addEventListener("click", () => {
    switchConfigurationSubtab("manage");
});



activateInspectionRoisBtn.addEventListener("click", () => {
    if (selectedInspectionRois.size === 0) {
        alert("Please select at least one ROI to activate.");
        return;
    }

    const selectedNames = Array.from(selectedInspectionRois);

    const confirmed = confirm(
        `Activate ${selectedNames.length} ROI(s) for inspection?\n\n` +
        selectedNames.join("\n")
    );

    if (!confirmed) {
        return;
    }

    activeInspectionRois.clear();

    selectedNames.forEach(name => {
        activeInspectionRois.add(name);
    });
    // selectedInspectionRois.clear();

    renderInspectionRoiCanvas();
    updateInspectionButton();

    alert(
        `Successfully activated ${selectedNames.length} ROI(s):\n\n` +
        selectedNames.join("\n")
    );
});



deactivateInspectionRoisBtn.addEventListener("click", () => {
    const roisToDeactivate = [...selectedInspectionRois].filter(
        name => activeInspectionRois.has(name)
    );

    if (roisToDeactivate.length === 0) {
        alert("Please select at least one activated ROI to deactivate.");
        return;
    }

    const confirmed = confirm(
        `Deactivate ${roisToDeactivate.length} selected ROI(s)?\n\n` +
        roisToDeactivate.join("\n")
    );

    if (!confirmed) {
        return;
    }

    roisToDeactivate.forEach(name => {
        activeInspectionRois.delete(name);
    });

    renderInspectionRoiCanvas();
    updateInspectionButton();

    alert(
        `Successfully deactivated ${roisToDeactivate.length} ROI(s).`
    );
});






// -------------------- INITIALIZE APPLICATION --------------------

async function initialize() {
    setMode("select");
    setActiveTab("inspection");

    await loadSavedReference();
    await loadRois();

    updateSaveButton();
    updateInspectionButton();

    console.log("PCB Vision frontend initialized.");
}

initialize();
