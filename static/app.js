// // -------------------- DOM ELEMENTS --------------------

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

// const renameRoiBtn = document.getElementById("renameRoiBtn");
// const deleteRoiBtn = document.getElementById("deleteRoiBtn");
// const saveRoisBtn = document.getElementById("saveRoisBtn");

// const testInput = document.getElementById("testInput");
// const testInfo = document.getElementById("testInfo");
// const inspectBtn = document.getElementById("inspectBtn");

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


// function updateInspectionButton() {
//     inspectBtn.disabled =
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

// function getCanvasPoint(event) {
//     const rect = canvas.getBoundingClientRect();

//     if (!rect.width || !rect.height) {
//         return { x: 0, y: 0 };
//     }

//     // Convert displayed canvas coordinates to original image pixels.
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
//     // Selected ROI gets priority when regions overlap.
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

//         // Draw the resize handle for the selected ROI.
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

//         // Draw the ROI label.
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

//     // Draw the live rectangle while creating an ROI.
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

//         const title = document.createElement("strong");
//         title.textContent = name;

//         const dimensions = document.createElement("small");

//         dimensions.textContent =
//             `Position: ${roi.x}, ${roi.y}\n` +
//             `Size: ${roi.width} × ${roi.height}`;

//         dimensions.style.whiteSpace = "pre-line";

//         details.append(title, dimensions);
//         item.append(number, details);

//         function selectItem() {
//             selectedRoi = name;

//             renderRoiList();
//             renderCanvas();

//             updateRoiActions();
//         }

//         item.addEventListener("click", selectItem);

//         item.addEventListener("keydown", event => {
//             if (event.key === "Enter" || event.key === " ") {
//                 event.preventDefault();
//                 selectItem();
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
//         const data = await apiRequest("/api/rois");

//         rois = {};

//         for (const [name, roi] of Object.entries(data)) {
//             rois[name] = cloneRoi(roi);
//         }

//         savedRoisSnapshot = JSON.stringify(rois);
//         selectedRoi = null;

//         renderRoiList();
//         renderCanvas();

//     } catch (error) {
//         showToast(
//             `Could not load ROIs: ${error.message}`,
//             true
//         );
//     }
// }


// // -------------------- REFERENCE IMAGE --------------------

// function setReferenceImage(url) {
//     return new Promise((resolve, reject) => {
//         const image = new Image();

//         image.onload = () => {
//             referenceImage = image;

//             canvas.width = image.naturalWidth;
//             canvas.height = image.naturalHeight;

//             canvas.hidden = false;
//             canvasPlaceholder.hidden = true;

//             referenceBadge.textContent = "Reference ready";
//             referenceBadge.className = "badge pass";

//             referenceInfo.textContent =
//                 `Image size: ${image.naturalWidth} × ` +
//                 `${image.naturalHeight} pixels.`;

//             renderCanvas();
//             renderRoiList();
//             updateInspectionButton();

//             resolve(image);
//         };

//         image.onerror = () => {
//             reject(new Error("Unable to display the reference image."));
//         };

//         image.src = url;
//     });
// }


// uploadReferenceBtn.addEventListener("click", async () => {
//     const file = referenceInput.files[0];

//     if (!file) {
//         showToast("Choose a reference image first.", true);
//         return;
//     }

//     if (
//         hasUnsavedChanges() &&
//         !confirm(
//             "You have unsaved ROI changes. Continue uploading a new reference image?"
//         )
//     ) {
//         return;
//     }

//     const formData = new FormData();
//     formData.append("image", file);

//     uploadReferenceBtn.disabled = true;
//     uploadReferenceBtn.textContent = "Uploading...";

//     try {
//         const data = await apiRequest("/api/reference", {
//             method: "POST",
//             body: formData
//         });

//         await setReferenceImage(
//             `${data.url}?t=${Date.now()}`
//         );

//         // Retain the saved ROI coordinates.
//         // Verify that they still match the new reference image.
//         await loadRois();

//         referenceInfo.textContent =
//             `Reference: ${data.width} × ${data.height} pixels. ` +
//             "Check the saved ROI positions before inspection.";

//         updateInspectionButton();

//         showToast("Reference image uploaded successfully.");

//     } catch (error) {
//         showToast(error.message, true);

//     } finally {
//         uploadReferenceBtn.disabled = false;
//         uploadReferenceBtn.textContent = "Upload reference";
//     }
// });


// // -------------------- MODE BUTTONS --------------------

// drawModeBtn.addEventListener("click", () => {
//     if (!referenceImage) {
//         showToast("Upload a reference image first.", true);
//         return;
//     }

//     setMode("draw");
// });


// selectModeBtn.addEventListener("click", () => {
//     setMode("select");
// });


// cancelSelectionBtn.addEventListener("click", () => {
//     selectedRoi = null;

//     isPointerDown = false;
//     dragStart = null;
//     dragEnd = null;
//     dragAction = null;

//     setMode("select");

//     renderRoiList();
//     renderCanvas();
// });


// // -------------------- POINTER DOWN --------------------

// canvas.addEventListener("pointerdown", event => {
//     if (!referenceImage) {
//         return;
//     }

//     if (event.button !== 0) {
//         return;
//     }

//     const point = getCanvasPoint(event);

//     if (mode === "draw") {
//         // Store the START coordinate separately.
//         // This is important: do not overwrite dragStart.
//         isPointerDown = true;
//         dragStart = point;
//         dragEnd = point;

//         dragAction = {
//             type: "draw"
//         };

//         canvas.setPointerCapture(event.pointerId);

//         renderCanvas();
//         return;
//     }

//     // SELECT MODE
//     const hit = hitTestRoi(point);

//     if (!hit) {
//         selectedRoi = null;

//         renderRoiList();
//         renderCanvas();

//         return;
//     }

//     selectedRoi = hit;

//     const roi = rois[hit];

//     dragStart = point;
//     dragEnd = null;
//     isPointerDown = true;

//     dragAction = {
//         type: isOnResizeHandle(point, roi)
//             ? "resize"
//             : "move",

//         roiName: hit,
//         original: cloneRoi(roi),
//         startPoint: point
//     };

//     canvas.setPointerCapture(event.pointerId);

//     renderRoiList();
//     renderCanvas();
// });


// // -------------------- POINTER MOVE --------------------

// canvas.addEventListener("pointermove", event => {
//     if (!isPointerDown || !dragStart || !dragAction) {
//         return;
//     }

//     const point = getCanvasPoint(event);

//     if (dragAction.type === "draw") {
//         // Update END coordinate only.
//         dragEnd = point;

//         renderCanvas();
//         return;
//     }

//     const roi = rois[dragAction.roiName];

//     if (!roi) {
//         return;
//     }

//     const original = dragAction.original;
//     const start = dragAction.startPoint;

//     if (dragAction.type === "move") {
//         roi.x = Math.round(
//             original.x + point.x - start.x
//         );

//         roi.y = Math.round(
//             original.y + point.y - start.y
//         );

//         roi.x = Math.max(
//             0,
//             Math.min(canvas.width - roi.width, roi.x)
//         );

//         roi.y = Math.max(
//             0,
//             Math.min(canvas.height - roi.height, roi.y)
//         );
//     }

//     if (dragAction.type === "resize") {
//         roi.width = Math.max(
//             MIN_ROI_SIZE,
//             Math.min(
//                 canvas.width - roi.x,
//                 Math.round(point.x - roi.x)
//             )
//         );

//         roi.height = Math.max(
//             MIN_ROI_SIZE,
//             Math.min(
//                 canvas.height - roi.y,
//                 Math.round(point.y - roi.y)
//             )
//         );
//     }

//     renderCanvas();
// });


// // -------------------- FINISH POINTER ACTION --------------------

// function finishPointerAction(event) {
//     if (!isPointerDown || !dragStart || !dragAction) {
//         return;
//     }

//     const action = dragAction;

//     // Use the actual release position.
//     const releasePoint = getCanvasPoint(event);

//     const start = { ...dragStart };

//     isPointerDown = false;

//     dragStart = null;
//     dragEnd = null;
//     dragAction = null;

//     if (
//         event.pointerId !== undefined &&
//         canvas.hasPointerCapture(event.pointerId)
//     ) {
//         canvas.releasePointerCapture(event.pointerId);
//     }

//     if (action.type === "draw") {
//         // Calculate the rectangle from the ORIGINAL START
//         // and the ACTUAL END coordinates.
//         const left = Math.round(
//             Math.min(start.x, releasePoint.x)
//         );

//         const top = Math.round(
//             Math.min(start.y, releasePoint.y)
//         );

//         const width = Math.round(
//             Math.abs(releasePoint.x - start.x)
//         );

//         const height = Math.round(
//             Math.abs(releasePoint.y - start.y)
//         );

//         if (width < MIN_ROI_SIZE || height < MIN_ROI_SIZE) {
//             renderCanvas();

//             showToast(
//                 "ROI is too small. Drag a larger rectangle.",
//                 true
//             );

//             return;
//         }

//         const enteredName = prompt(
//             "Enter a unique name for this ROI:"
//         );

//         if (!enteredName || !enteredName.trim()) {
//             renderCanvas();
//             return;
//         }

//         const name = enteredName.trim();

//         if (
//             Object.prototype.hasOwnProperty.call(rois, name)
//         ) {
//             renderCanvas();

//             showToast(
//                 "That ROI name already exists. Use another name.",
//                 true
//             );

//             return;
//         }

//         rois[name] = {
//             x: left,
//             y: top,
//             width: width,
//             height: height
//         };

//         selectedRoi = name;

//         renderRoiList();
//         renderCanvas();

//         showToast(
//             `ROI "${name}" created. Click Save all ROIs.`
//         );

//         return;
//     }

//     renderRoiList();
//     renderCanvas();
//     updateSaveButton();
//     updateInspectionButton();
// }


// canvas.addEventListener("pointerup", finishPointerAction);
// canvas.addEventListener("pointercancel", finishPointerAction);


// // -------------------- RENAME ROI --------------------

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

// testInput.addEventListener("change", () => {
//     const file = testInput.files[0];

//     testInfo.textContent = file
//         ? `Selected: ${file.name} (${(file.size / (1024 * 1024)).toFixed(2)} MB)`
//         : "No test image selected.";

//     resultsSection.hidden = true;
//     inspectionError.hidden = true;

//     updateInspectionButton();
// });


// // -------------------- RUN INSPECTION --------------------

// inspectBtn.addEventListener("click", async () => {
//     const file = testInput.files[0];

//     if (!file) {
//         showToast("Choose a test image first.", true);
//         return;
//     }

//     if (hasUnsavedChanges()) {
//         showToast(
//             "Save your ROI changes before inspection.",
//             true
//         );

//         return;
//     }

//     const formData = new FormData();
//     formData.append("image", file);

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
//         inspectBtn.textContent = "Run inspection";
//         updateInspectionButton();
//     }
// });


// // -------------------- UNSAVED CHANGES WARNING --------------------

// window.addEventListener("beforeunload", event => {
//     if (hasUnsavedChanges()) {
//         event.preventDefault();
//         event.returnValue = "";
//     }
// });


// // -------------------- INITIALIZE APPLICATION --------------------

// async function initialize() {
//     setMode("select");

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

const canvas = document.getElementById("roiCanvas");
const ctx = canvas.getContext("2d");
const canvasPlaceholder = document.getElementById("canvasPlaceholder");

const roiList = document.getElementById("roiList");
const roiCount = document.getElementById("roiCount");

const drawModeBtn = document.getElementById("drawModeBtn");
const selectModeBtn = document.getElementById("selectModeBtn");
const cancelSelectionBtn = document.getElementById("cancelSelectionBtn");

const renameRoiBtn = document.getElementById("renameRoiBtn");
const deleteRoiBtn = document.getElementById("deleteRoiBtn");
const saveRoisBtn = document.getElementById("saveRoisBtn");

const testInput = document.getElementById("testInput");
const testInfo = document.getElementById("testInfo");
const inspectBtn = document.getElementById("inspectBtn");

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

let isPointerDown = false;
let dragStart = null;
let dragEnd = null;
let dragAction = null;

let toastTimer = null;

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


function updateInspectionButton() {
    inspectBtn.disabled =
        !referenceImage ||
        !testInput.files.length ||
        Object.keys(rois).length === 0 ||
        hasUnsavedChanges();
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

function getCanvasPoint(event) {
    const rect = canvas.getBoundingClientRect();

    if (!rect.width || !rect.height) {
        return { x: 0, y: 0 };
    }

    return {
        x: Math.max(
            0,
            Math.min(
                canvas.width,
                (event.clientX - rect.left) * canvas.width / rect.width
            )
        ),
        y: Math.max(
            0,
            Math.min(
                canvas.height,
                (event.clientY - rect.top) * canvas.height / rect.height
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

        const title = document.createElement("strong");
        title.textContent = name;

        const dimensions = document.createElement("small");

        dimensions.textContent =
            `Position: ${roi.x}, ${roi.y}\n` +
            `Size: ${roi.width} × ${roi.height}`;

        dimensions.style.whiteSpace = "pre-line";

        details.append(title, dimensions);
        item.append(number, details);

        function selectItem() {
            selectedRoi = name;

            renderRoiList();
            renderCanvas();

            updateRoiActions();
        }

        item.addEventListener("click", selectItem);

        item.addEventListener("keydown", event => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                selectItem();
            }
        });

        roiList.appendChild(item);
    });

    updateRoiActions();
    updateSaveButton();
    updateInspectionButton();
}


// -------------------- LOAD EXISTING ROIS --------------------

async function loadRois() {
    try {
        const data = await apiRequest("/api/rois");

        rois = {};

        for (const [name, roi] of Object.entries(data)) {
            rois[name] = cloneRoi(roi);
        }

        savedRoisSnapshot = JSON.stringify(rois);
        selectedRoi = null;

        renderRoiList();
        renderCanvas();

    } catch (error) {
        showToast(
            `Could not load ROIs: ${error.message}`,
            true
        );
    }
}


// -------------------- REFERENCE IMAGE --------------------

function setReferenceImage(url) {
    return new Promise((resolve, reject) => {
        const image = new Image();

        image.onload = () => {
            referenceImage = image;

            canvas.width = image.naturalWidth;
            canvas.height = image.naturalHeight;

            canvas.hidden = false;
            canvasPlaceholder.hidden = true;

            referenceBadge.textContent = "Reference ready";
            referenceBadge.className = "badge pass";

            referenceInfo.textContent =
                `Image size: ${image.naturalWidth} × ` +
                `${image.naturalHeight} pixels.`;

            renderCanvas();
            renderRoiList();
            updateInspectionButton();

            resolve(image);
        };

        image.onerror = () => {
            reject(new Error("Unable to display the reference image."));
        };

        image.src = url;
    });
}


uploadReferenceBtn.addEventListener("click", async () => {
    const file = referenceInput.files[0];

    if (!file) {
        showToast("Choose a reference image first.", true);
        return;
    }

    if (
        hasUnsavedChanges() &&
        !confirm(
            "You have unsaved ROI changes. Continue uploading a new reference image?"
        )
    ) {
        return;
    }

    const formData = new FormData();
    formData.append("image", file);

    uploadReferenceBtn.disabled = true;
    uploadReferenceBtn.textContent = "Uploading...";

    try {
        const data = await apiRequest("/api/reference", {
            method: "POST",
            body: formData
        });

        await setReferenceImage(
            `${data.url}?t=${Date.now()}`
        );

        await loadRois();

        referenceInfo.textContent =
            `Reference: ${data.width} × ${data.height} pixels. ` +
            "Check the saved ROI positions before inspection.";

        updateInspectionButton();

        showToast("Reference image uploaded successfully.");

    } catch (error) {
        showToast(error.message, true);

    } finally {
        uploadReferenceBtn.disabled = false;
        uploadReferenceBtn.textContent = "Save reference image";
    }
});


// -------------------- MODE BUTTONS --------------------

drawModeBtn.addEventListener("click", () => {
    if (!referenceImage) {
        showToast("Upload a reference image first.", true);
        return;
    }

    setMode("draw");
});


selectModeBtn.addEventListener("click", () => {
    setMode("select");
});


cancelSelectionBtn.addEventListener("click", () => {
    selectedRoi = null;

    isPointerDown = false;
    dragStart = null;
    dragEnd = null;
    dragAction = null;

    setMode("select");

    renderRoiList();
    renderCanvas();
});


// -------------------- POINTER DOWN --------------------

canvas.addEventListener("pointerdown", event => {
    if (!referenceImage) {
        return;
    }

    if (event.button !== 0) {
        return;
    }

    const point = getCanvasPoint(event);

    if (mode === "draw") {
        isPointerDown = true;
        dragStart = point;
        dragEnd = point;

        dragAction = {
            type: "draw"
        };

        canvas.setPointerCapture(event.pointerId);

        renderCanvas();
        return;
    }

    const hit = hitTestRoi(point);

    if (!hit) {
        selectedRoi = null;

        renderRoiList();
        renderCanvas();

        return;
    }

    selectedRoi = hit;

    const roi = rois[hit];

    dragStart = point;
    dragEnd = null;
    isPointerDown = true;

    dragAction = {
        type: isOnResizeHandle(point, roi)
            ? "resize"
            : "move",

        roiName: hit,
        original: cloneRoi(roi),
        startPoint: point
    };

    canvas.setPointerCapture(event.pointerId);

    renderRoiList();
    renderCanvas();
});


// -------------------- POINTER MOVE --------------------

canvas.addEventListener("pointermove", event => {
    if (!isPointerDown || !dragStart || !dragAction) {
        return;
    }

    const point = getCanvasPoint(event);

    if (dragAction.type === "draw") {
        dragEnd = point;

        renderCanvas();
        return;
    }

    const roi = rois[dragAction.roiName];

    if (!roi) {
        return;
    }

    const original = dragAction.original;
    const start = dragAction.startPoint;

    if (dragAction.type === "move") {
        roi.x = Math.round(
            original.x + point.x - start.x
        );

        roi.y = Math.round(
            original.y + point.y - start.y
        );

        roi.x = Math.max(
            0,
            Math.min(canvas.width - roi.width, roi.x)
        );

        roi.y = Math.max(
            0,
            Math.min(canvas.height - roi.height, roi.y)
        );
    }

    if (dragAction.type === "resize") {
        roi.width = Math.max(
            MIN_ROI_SIZE,
            Math.min(
                canvas.width - roi.x,
                Math.round(point.x - roi.x)
            )
        );

        roi.height = Math.max(
            MIN_ROI_SIZE,
            Math.min(
                canvas.height - roi.y,
                Math.round(point.y - roi.y)
            )
        );
    }

    renderCanvas();
});

// -------------------- FINISH POINTER ACTION --------------------

function finishPointerAction(event) {
    if (!isPointerDown || !dragStart || !dragAction) {
        return;
    }

    const action = dragAction;
    const releasePoint = getCanvasPoint(event);
    const start = { ...dragStart };

    isPointerDown = false;

    dragStart = null;
    dragEnd = null;
    dragAction = null;

    if (
        event.pointerId !== undefined &&
        canvas.hasPointerCapture(event.pointerId)
    ) {
        canvas.releasePointerCapture(event.pointerId);
    }

    if (action.type === "draw") {
        const left = Math.round(
            Math.min(start.x, releasePoint.x)
        );

        const top = Math.round(
            Math.min(start.y, releasePoint.y)
        );

        const width = Math.round(
            Math.abs(releasePoint.x - start.x)
        );

        const height = Math.round(
            Math.abs(releasePoint.y - start.y)
        );

        if (width < MIN_ROI_SIZE || height < MIN_ROI_SIZE) {
            renderCanvas();

            showToast(
                "ROI is too small. Drag a larger rectangle.",
                true
            );

            return;
        }

        const enteredName = prompt(
            "Enter a unique name for this ROI:"
        );

        if (!enteredName || !enteredName.trim()) {
            renderCanvas();
            return;
        }

        const name = enteredName.trim();

        if (
            Object.prototype.hasOwnProperty.call(rois, name)
        ) {
            renderCanvas();

            showToast(
                "That ROI name already exists. Use another name.",
                true
            );

            return;
        }

        rois[name] = {
            x: left,
            y: top,
            width: width,
            height: height
        };

        selectedRoi = name;

        renderRoiList();
        renderCanvas();

        showToast(
            `ROI "${name}" created. Click Save all ROIs.`
        );

        return;
    }

    renderRoiList();
    renderCanvas();
    updateSaveButton();
    updateInspectionButton();
}


canvas.addEventListener("pointerup", finishPointerAction);
canvas.addEventListener("pointercancel", finishPointerAction);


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

inspectBtn.addEventListener("click", async () => {
    const file = testInput.files[0];

    if (!file) {
        showToast("Choose a test image first.", true);
        return;
    }

    if (hasUnsavedChanges()) {
        showToast(
            "Save your ROI changes before inspection.",
            true
        );

        return;
    }

    const formData = new FormData();
    formData.append("image", file);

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
        inspectBtn.textContent = "Run inspection";
        updateInspectionButton();
    }
});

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

    inspectionTab.setAttribute("aria-selected", String(showInspection));
    configurationTab.setAttribute("aria-selected", String(!showInspection));

    // Repaint the ROI canvas after its tab becomes visible.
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
        await setReferenceImage(
            `/uploads/reference_image.jpg?t=${Date.now()}`
        );

        referenceInfo.textContent =
            `Saved reference loaded: ${referenceImage.naturalWidth} × ` +
            `${referenceImage.naturalHeight} pixels.`;

        return true;

    } catch (error) {
        referenceImage = null;
        canvas.hidden = true;
        canvasPlaceholder.hidden = false;

        referenceBadge.textContent = "Not configured";
        referenceBadge.className = "badge neutral";

        referenceInfo.textContent =
            "No saved reference image was found. Open Reference & ROI Configuration to upload one.";

        updateSaveButton();
        updateInspectionButton();

        return false;
    }
}


// -------------------- INITIALIZE APPLICATION --------------------

async function initialize() {
    setMode("select");
    setActiveTab("inspection");

    // Load the persistent reference image and saved ROI configuration.
    await loadSavedReference();
    await loadRois();

    updateSaveButton();
    updateInspectionButton();

    console.log("PCB Vision frontend initialized.");
}

initialize();

