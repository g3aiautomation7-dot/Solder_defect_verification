 // -------------------- DOM ELEMENTS --------------------

// const referenceInput = document.getElementById("referenceInput");
// const uploadReferenceBtn = document.getElementById("uploadReferenceBtn");
// const referenceBadge = document.getElementById("referenceBadge");
// const referenceInfo = document.getElementById("referenceInfo");

const referenceInput = document.getElementById("referenceInput");

const uploadReferenceInspectionBtn = document.getElementById(
    "uploadReferenceInspectionBtn"
);

const uploadReferenceManageBtn = document.getElementById(
    "uploadReferenceManageBtn"
);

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

// -------------------- PCB AREA ELEMENTS --------------------

// const areaList = document.getElementById("areaList");
// const selectedAreaWorkspace = document.getElementById(
//     "selectedAreaWorkspace"
// );
// const selectedAreaTitle = document.getElementById("selectedAreaTitle");

// -------------------- PCB AREA ELEMENTS --------------------

const areaList = document.getElementById("areaList");

const selectedAreaWorkspace = document.getElementById(
    "selectedAreaWorkspace"
);

const selectedAreaTitle = document.getElementById("selectedAreaTitle");

// Previous / Next navigation elements
const previousAreaBtn = document.getElementById("previousAreaBtn");
const nextAreaBtn = document.getElementById("nextAreaBtn");
const areaProgress = document.getElementById("areaProgress");

// Manage ROIs navigation buttons
const previousAreaManageBtn =
    document.getElementById("previousAreaManageBtn");

const nextAreaManageBtn =
    document.getElementById("nextAreaManageBtn");


/* -------------------- ADVANCED ROI EDITOR ELEMENTS -------------------- */

const openAdvancedRoiEditorBtn = document.getElementById(
    "openAdvancedRoiEditorBtn"
);

const advancedRoiEditor = document.getElementById(
    "advancedRoiEditor"
);

const closeAdvancedRoiEditorBtn = document.getElementById(
    "closeAdvancedRoiEditorBtn"
);

const advancedCanvas = document.getElementById("advancedRoiCanvas");
const advancedRenameRoiBtn = document.getElementById("advancedRenameRoiBtn");
const advancedDeleteRoiBtn = document.getElementById("advancedDeleteRoiBtn");
const advancedSaveRoisBtn = document.getElementById("advancedSaveRoisBtn");
const advancedCtx = advancedCanvas.getContext("2d");

// Advanced Editor Zoom Controls
const advancedZoomInBtn = document.getElementById("advancedZoomInBtn");
const advancedZoomOutBtn = document.getElementById("advancedZoomOutBtn");
const advancedFitScreenBtn = document.getElementById("advancedFitScreenBtn");
const advancedActualSizeBtn = document.getElementById("advancedActualSizeBtn");
const advancedZoomLevel = document.getElementById("advancedZoomLevel");

// Advanced Editor Mode Controls
const advancedDrawRoiBtn = document.getElementById("advancedDrawRoiBtn");
const advancedPanBtn = document.getElementById("advancedPanBtn");

// Advanced Editor Rotation
const advancedRotateBtn = document.getElementById("advancedRotateBtn");

let advancedRotation = 0;

const advancedCanvasContainer = document.getElementById(
    "advancedCanvasContainer"
);

// Advanced ROI Editor: Zoom and Pan State
let advancedZoom = 1;
let advancedPanX = 0;
let advancedPanY = 0;

let advancedIsPanning = false;
let advancedPanStartX = 0;
let advancedPanStartY = 0;

let advancedPanMode = false;
let advancedSpacePressed = false;

const ADVANCED_MIN_ZOOM = 0.2;
const ADVANCED_MAX_ZOOM = 5;
const ADVANCED_ZOOM_STEP = 0.2;

const advancedCanvasPlaceholder = document.getElementById(
    "advancedCanvasPlaceholder"
);

// const testInput = document.getElementById("testInput");
// const testInfo = document.getElementById("testInfo");
// const inspectBtn = document.getElementById("inspectBtn");

// -------------------- FIVE PCB TEST IMAGE INPUTS --------------------

const testInputs = [
    document.getElementById("testInputArea1"),
    document.getElementById("testInputArea2"),
    document.getElementById("testInputArea3"),
    document.getElementById("testInputArea4"),
    document.getElementById("testInputArea5")
];

const testInfos = [
    document.getElementById("testInfoArea1"),
    document.getElementById("testInfoArea2"),
    document.getElementById("testInfoArea3"),
    document.getElementById("testInfoArea4"),
    document.getElementById("testInfoArea5")
];

const testInfo = document.getElementById("testInfo");
const inspectBtn = document.getElementById("inspectBtn");
// const inspectBtn = {
//     disabled: false,
//     textContent: "Run inspection"
// };

// const inspectionError = document.getElementById("inspectionError");
// const resultsSection = document.getElementById("resultsSection");
// const resultsTable = document.getElementById("resultsTable");

// const overallStatus = document.getElementById("overallStatus");
// const overallBadge = document.getElementById("overallBadge");
// const resultSummaryText = document.getElementById("resultSummaryText");

// const resultImage = document.getElementById("resultImage");
// const openResultLink = document.getElementById("openResultLink");

// -------------------- INSPECTION RESULTS ELEMENTS --------------------

const inspectionError = document.getElementById("inspectionError");
const resultsSection = document.getElementById("resultsSection");

// Five-area results container.
const areaResultsContainer =
    document.getElementById("areaResultsContainer");

const areaResultCounts =
    document.getElementById("areaResultCounts");

// Overall inspection status.
const overallStatus = document.getElementById("overallStatus");
const overallBadge = document.getElementById("overallBadge");
const resultSummaryText = document.getElementById("resultSummaryText");

const toastElement = document.getElementById("toast");
const editorHint = document.getElementById("editorHint");

const inspectionTab = document.getElementById("inspectionTab");
const configurationTab = document.getElementById("configurationTab");
const inspectionPage = document.getElementById("inspectionPage");
const configurationPage = document.getElementById("configurationPage");


// -------------------- APPLICATION STATE --------------------

// Five independent PCB inspection areas.
const PCB_AREAS = [
    { id: "area1", name: "PCB Area 1" },
    { id: "area2", name: "PCB Area 2" },
    { id: "area3", name: "PCB Area 3" },
    { id: "area4", name: "PCB Area 4" },
    { id: "area5", name: "PCB Area 5" }
];

// Currently selected PCB area.
let currentAreaId = null;

// Store independent configuration for every PCB area.
const areaConfigurations = {};

PCB_AREAS.forEach(area => {
    areaConfigurations[area.id] = {
        referenceImage: null,
        referenceFilename: null,

        rois: {},
        savedRoisSnapshot: "{}",

        selectedRoi: null,

        selectedInspectionRois: new Set(),
        activeInspectionRois: new Set()
    };
});

// Active editor state.
// These variables represent the currently selected PCB area.
let rois = {};
let savedRoisSnapshot = "{}";

let selectedRoi = null;
let mode = "select";

let referenceImage = null;

let selectedInspectionRois = new Set();
let activeInspectionRois = new Set();

let isPointerDown = false;
let dragStart = null;
let dragEnd = null;
let dragAction = null;

let toastTimer = null;
let isInspecting = false;

const MIN_ROI_SIZE = 5;
const HANDLE_SIZE = 14;

// -------------------- PCB AREA MANAGEMENT --------------------

function saveCurrentAreaState() {
    if (!currentAreaId) return;

    const config = areaConfigurations[currentAreaId];

    config.referenceImage = referenceImage;
    config.rois = JSON.parse(JSON.stringify(rois));
    config.savedRoisSnapshot = savedRoisSnapshot;
    config.selectedRoi = selectedRoi;

    config.selectedInspectionRois = new Set(selectedInspectionRois);
    config.activeInspectionRois = new Set(activeInspectionRois);
}

function updateAreaNavigation() {
    const currentIndex = PCB_AREAS.findIndex(
        area => area.id === currentAreaId
    );

    if (areaProgress) {
        areaProgress.textContent =
            currentIndex >= 0
                ? `Area ${currentIndex + 1} of ${PCB_AREAS.length}`
                : `Area 1 of ${PCB_AREAS.length}`;
    }

    if (previousAreaBtn) {
        previousAreaBtn.disabled = currentIndex <= 0;
    }

    if (nextAreaBtn) {
        nextAreaBtn.disabled =
            currentIndex >= PCB_AREAS.length - 1;
    }
    // Synchronize Manage ROIs navigation buttons
    if (previousAreaManageBtn) {
        previousAreaManageBtn.disabled = currentIndex <= 0;
    }

    if (nextAreaManageBtn) {
        nextAreaManageBtn.disabled =
            currentIndex >= PCB_AREAS.length - 1;
    }
}


function renderAreaList() {
    if (!areaList) return;

    areaList.innerHTML = "";

    PCB_AREAS.forEach(area => {
        const config = areaConfigurations[area.id];

        const isSelected = currentAreaId === area.id;
        const hasReference = !!config.referenceImage;

        const card = document.createElement("button");

        card.type = "button";
        card.className = "area-card";

        if (isSelected) {
            card.classList.add("active");
        }

        card.innerHTML = `
            <div class="area-card-content">
                <div class="area-card-title">${area.name}</div>
                <div class="area-card-status">
                    ${hasReference ? "Reference configured" : "Reference not configured"}
                </div>
            </div>
            <span class="area-card-arrow">›</span>
        `;

        card.addEventListener("click", () => {
            selectPCBarea(area.id);
        });

        areaList.appendChild(card);
    });
}


// function selectPCBarea(areaId) {
//     const area = PCB_AREAS.find(item => item.id === areaId);

//     if (!area) return;

//     // Save the currently active area's state before switching.
//     saveCurrentAreaState();

//     currentAreaId = areaId;

//     const config = areaConfigurations[areaId];

//     // Load the selected area's configuration.
//     referenceImage = config.referenceImage;
//     rois = JSON.parse(JSON.stringify(config.rois));
//     savedRoisSnapshot = config.savedRoisSnapshot;

//     selectedRoi = config.selectedRoi;

//     selectedInspectionRois =
//         new Set(config.selectedInspectionRois);

//     activeInspectionRois =
//         new Set(config.activeInspectionRois);

//     // Update workspace.
//     selectedAreaWorkspace.hidden = false;
//     selectedAreaTitle.textContent = area.name;

//     // Reset advanced editor state.
//     advancedRotation = 0;
//     advancedZoom = 1;
//     advancedPanX = 0;
//     advancedPanY = 0;

//     // Update reference image display.
//     if (referenceImage && referenceImage.complete) {
//         canvas.width = referenceImage.naturalWidth;
//         canvas.height = referenceImage.naturalHeight;

//         canvas.hidden = false;
//         canvasPlaceholder.hidden = true;

//         referenceBadge.textContent = "Configured";
//         referenceBadge.className = "badge success";

//         referenceInfo.textContent =
//             `Reference image: ${referenceImage.naturalWidth} × ` +
//             `${referenceImage.naturalHeight} pixels.`;
//     } else {
//         referenceImage = null;

//         canvas.hidden = true;
//         canvasPlaceholder.hidden = false;

//         referenceBadge.textContent = "Not configured";
//         referenceBadge.className = "badge neutral";

//         referenceInfo.textContent =
//             "Upload a reference image for this PCB area.";
//     }

//     // Refresh the existing ROI editor.
//     renderRoiList();
//     renderCanvas();
//     renderInspectionRoiCanvas();
//     renderAdvancedRoiCanvas();

//     updateRoiActions();
//     updateSaveButton();
//     updateInspectionButton();

//     renderAreaList();

//     showToast(`${area.name} selected.`);
// }


async function selectPCBarea(areaId) {
    const area = PCB_AREAS.find(item => item.id === areaId);

    if (!area) return;

    // Save the previously selected area's state.
    saveCurrentAreaState();

    // Set the newly selected area.
    currentAreaId = areaId;

    // Clear any pending reference image selection
    if (referenceInput) {
        referenceInput.value = "";
    }

    updateAreaNavigation();

    const config = areaConfigurations[areaId];

    // Reset editor state before loading the selected area's data.
    referenceImage = null;

    rois = {};
    savedRoisSnapshot = "{}";

    selectedRoi = null;

    selectedInspectionRois =
        new Set(config.selectedInspectionRois);

    activeInspectionRois =
        new Set(config.activeInspectionRois);

    // Reset advanced editor state.
    advancedRotation = 0;
    advancedZoom = 1;
    advancedPanX = 0;
    advancedPanY = 0;

    // Show the selected area's workspace.
    selectedAreaWorkspace.hidden = false;
    selectedAreaTitle.textContent = area.name;

    // Display loading state.
    referenceBadge.textContent = "Loading...";
    referenceBadge.className = "badge neutral";

    referenceInfo.textContent =
        "Loading reference image and ROI configuration...";

    canvas.hidden = true;
    canvasPlaceholder.hidden = false;

    renderAreaList();

    try {
        // Load the selected area's saved reference image.
        await loadSavedReference();

        // Load the selected area's saved ROIs.
        await loadRois();

        // Refresh the editor.
        renderRoiList();
        renderCanvas();
        renderInspectionRoiCanvas();
        renderAdvancedRoiCanvas();

        updateRoiActions();
        updateSaveButton();
        updateInspectionButton();

        // Update the selected area's in-memory configuration.
        saveCurrentAreaState();

        renderAreaList();

        showToast(`${area.name} loaded successfully.`);

    } catch (error) {
        console.error(
            `Error loading ${area.name}:`,
            error
        );

        showToast(
            `Unable to load ${area.name}.`,
            true
        );
    }
}

// -------------------- PCB AREA PREVIOUS / NEXT NAVIGATION --------------------

async function navigatePCBarea(direction) {
    const currentIndex = PCB_AREAS.findIndex(
        area => area.id === currentAreaId
    );

    const nextIndex = currentIndex + direction;

    if (nextIndex < 0 || nextIndex >= PCB_AREAS.length) {
        return;
    }

    // Prevent repeated clicks while the next area is loading.
    previousAreaBtn.disabled = true;
    nextAreaBtn.disabled = true;

    try {
        await selectPCBarea(PCB_AREAS[nextIndex].id);
    } finally {
        updateAreaNavigation();
    }
}

// Previous button
previousAreaBtn.addEventListener("click", () => {
    navigatePCBarea(-1);
});

// Next button
nextAreaBtn.addEventListener("click", () => {
    navigatePCBarea(1);
});

// Manage ROIs navigation
previousAreaManageBtn.addEventListener("click", () => {
    navigatePCBarea(-1);
});

nextAreaManageBtn.addEventListener("click", () => {
    navigatePCBarea(1);
});


/* -------------------- ADVANCED ROI EDITOR OPEN / CLOSE -------------------- */

openAdvancedRoiEditorBtn.addEventListener("click", () => {

    if (!referenceImage || !referenceImage.complete) {
        showToast("Please load a reference PCB image first.", true);
        return;
    }

    advancedRoiEditor.hidden = false;

    document.body.style.overflow = "hidden";

    renderAdvancedRoiCanvas();

});

closeAdvancedRoiEditorBtn.addEventListener("click", () => {

    advancedRoiEditor.hidden = true;

    document.body.style.overflow = "";

});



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


/* -------------------- CUSTOM ROI NAME DIALOG -------------------- */

const roiDialogOverlay = document.getElementById("roiDialogOverlay");
const roiDialogTitle = document.getElementById("roiDialogTitle");
const roiDialogDescription = document.getElementById("roiDialogDescription");
const roiDialogInput = document.getElementById("roiDialogInput");
const roiDialogError = document.getElementById("roiDialogError");
const roiDialogConfirm = document.getElementById("roiDialogConfirm");
const roiDialogCancel = document.getElementById("roiDialogCancel");
const roiDialogClose = document.getElementById("roiDialogClose");

let roiDialogResolver = null;
let roiDialogMode = "add";
let roiDialogPreviousName = null;

function closeRoiNameDialog(value = null) {
    if (roiDialogOverlay.hidden) return;

    roiDialogOverlay.hidden = true;

    const resolver = roiDialogResolver;
    roiDialogResolver = null;

    if (resolver) {
        resolver(value);
    }
}

function showRoiNameDialog({
    mode = "add",
    initialName = "",
    roiNames = [],
    previousName = null
} = {}) {
    if (roiDialogResolver) {
        closeRoiNameDialog(null);
    }

    roiDialogMode = mode;
    roiDialogPreviousName = previousName;

    roiDialogTitle.textContent =
        mode === "rename" ? "Rename ROI" : "Add New ROI";

    roiDialogDescription.textContent =
        mode === "rename"
            ? "Enter a new descriptive name for this region of interest."
            : "Give this region of interest a descriptive name.";

    roiDialogInput.value = initialName;

    roiDialogInput.placeholder =
        mode === "rename" ? "Enter new ROI name" : "e.g. Capacitor_01";

    roiDialogConfirm.textContent =
        mode === "rename" ? "Save Name" : "Add ROI";

    roiDialogError.textContent = "";
    roiDialogError.hidden = true;
    roiDialogInput.removeAttribute("aria-invalid");

    roiDialogOverlay.hidden = false;

    requestAnimationFrame(() => {
        roiDialogInput.focus();

        if (mode === "rename") {
            roiDialogInput.select();
        }
    });

    return new Promise(resolve => {
        roiDialogResolver = resolve;
    });
}

function submitRoiNameDialog() {
    const cleanedName = roiDialogInput.value.trim();

    if (!cleanedName) {
        showRoiNameDialogError("Please enter an ROI name.");
        roiDialogInput.focus();
        return;
    }

    if (
        cleanedName !== roiDialogPreviousName &&
        Object.prototype.hasOwnProperty.call(rois, cleanedName)
    ) {
        showRoiNameDialogError(
            "An ROI with this name already exists. Choose another name."
        );
        roiDialogInput.focus();
        roiDialogInput.select();
        return;
    }

    closeRoiNameDialog(cleanedName);
}

function showRoiNameDialogError(message) {
    roiDialogError.textContent = message;
    roiDialogError.hidden = false;
    roiDialogInput.setAttribute("aria-invalid", "true");
}

roiDialogConfirm.addEventListener("click", submitRoiNameDialog);

roiDialogCancel.addEventListener("click", () => {
    closeRoiNameDialog(null);
});

roiDialogClose.addEventListener("click", () => {
    closeRoiNameDialog(null);
});

roiDialogOverlay.addEventListener("click", event => {
    if (event.target === roiDialogOverlay) {
        closeRoiNameDialog(null);
    }
});

roiDialogInput.addEventListener("input", () => {
    roiDialogError.hidden = true;
    roiDialogInput.removeAttribute("aria-invalid");
});

roiDialogInput.addEventListener("keydown", event => {
    if (event.key === "Enter") {
        event.preventDefault();
        submitRoiNameDialog();
    }

    if (event.key === "Escape") {
        closeRoiNameDialog(null);
    }
});



async function apiRequest(url, options = {}) {
    const response = await fetch(url, options);

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.error || "The request failed.");
    }

    return data;
}

function getAreaApiUrl(endpoint) {
    if (!currentAreaId) {
        throw new Error("Please select a PCB area first.");
    }

    return `${endpoint}?area_id=${encodeURIComponent(currentAreaId)}`;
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

// -------------------- UPDATE INSPECTION BUTTON --------------------

function updateInspectionButton() {
    if (!inspectBtn) return;

    const allAreasReady = PCB_AREAS.every(area => {
        const config = areaConfigurations[area.id];

        const hasReference = !!config.referenceImage;
        const hasRois = Object.keys(config.rois).length > 0;
        const hasActiveRois = config.activeInspectionRois.size > 0;
        const hasTestImage = !!testInputs[
            PCB_AREAS.indexOf(area)
        ]?.files?.length;

        return (
            hasReference &&
            hasRois &&
            hasActiveRois &&
            hasTestImage
        );
    });

    const hasUnsavedChanges = PCB_AREAS.some(area => {
        const config = areaConfigurations[area.id];

        return (
            JSON.stringify(config.rois) !==
            config.savedRoisSnapshot
        );
    });

    inspectBtn.disabled =
        isInspecting ||
        !allAreasReady ||
        hasUnsavedChanges;

    inspectBtn.textContent = isInspecting
        ? "Inspecting..."
        : "Inspect PCB";

    // Current area's ROI information.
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

function getAdvancedCanvasPoint(event) {

    const rect = advancedCanvas.getBoundingClientRect();

    if (!rect.width || !rect.height || !advancedCanvas.width || !advancedCanvas.height) {
        return { x: 0, y: 0 };
    }

    // Convert screen coordinates into canvas coordinates.
    const screenX = event.clientX - rect.left;
    const screenY = event.clientY - rect.top;

    const rotatedX =
        screenX * (advancedCanvas.width / rect.width);

    const rotatedY =
        screenY * (advancedCanvas.height / rect.height);

    const originalWidth = referenceImage.naturalWidth;
    const originalHeight = referenceImage.naturalHeight;

    let x, y;

    // Convert rotated coordinates back to original image coordinates.
    if (advancedRotation === 90) {
        x = rotatedY;
        y = originalHeight - rotatedX;

    } else if (advancedRotation === 180) {
        x = originalWidth - rotatedX;
        y = originalHeight - rotatedY;

    } else if (advancedRotation === 270) {
        x = originalWidth - rotatedY;
        y = rotatedX;

    } else {
        x = rotatedX;
        y = rotatedY;
    }

    return {
        x: Math.max(0, Math.min(originalWidth, x)),
        y: Math.max(0, Math.min(originalHeight, y))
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
function renderAdvancedRoiCanvas() {

    if (
        !referenceImage ||
        !referenceImage.complete ||
        !referenceImage.naturalWidth
    ) {
        advancedCanvas.hidden = true;
        advancedCanvasPlaceholder.hidden = false;
        return;
    }

    const originalWidth = referenceImage.naturalWidth;
    const originalHeight = referenceImage.naturalHeight;

    // Set canvas dimensions according to rotation.
    if (advancedRotation === 90 || advancedRotation === 270) {
        advancedCanvas.width = originalHeight;
        advancedCanvas.height = originalWidth;
    } else {
        advancedCanvas.width = originalWidth;
        advancedCanvas.height = originalHeight;
    }

    advancedCtx.clearRect(
        0,
        0,
        advancedCanvas.width,
        advancedCanvas.height
    );

    advancedCtx.save();

    // Apply rotation transformation.
    if (advancedRotation === 90) {
        advancedCtx.translate(originalHeight, 0);
        advancedCtx.rotate(Math.PI / 2);

    } else if (advancedRotation === 180) {
        advancedCtx.translate(originalWidth, originalHeight);
        advancedCtx.rotate(Math.PI);

    } else if (advancedRotation === 270) {
        advancedCtx.translate(0, originalWidth);
        advancedCtx.rotate(-Math.PI / 2);
    }

    // Draw original PCB image.
    advancedCtx.drawImage(
        referenceImage,
        0,
        0,
        originalWidth,
        originalHeight
    );

    // Draw existing ROIs using original image coordinates.
    for (const [name, roi] of Object.entries(rois)) {

        const selected = name === selectedRoi;
        const color = selected ? "#315efb" : "#16a36a";

        advancedCtx.save();

        advancedCtx.lineWidth = Math.max(
            2,
            originalWidth / 900
        );

        advancedCtx.strokeStyle = color;

        if (selected) {
            advancedCtx.fillStyle = "rgba(49, 94, 251, 0.12)";

            advancedCtx.fillRect(
                roi.x,
                roi.y,
                roi.width,
                roi.height
            );
        }

        advancedCtx.strokeRect(
            roi.x,
            roi.y,
            roi.width,
            roi.height
        );

        // ROI label.
        const fontSize = Math.max(
            12,
            originalWidth / 100
        );

        advancedCtx.font = `bold ${fontSize}px Arial`;

        const labelWidth =
            advancedCtx.measureText(name).width + 12;

        const labelHeight = fontSize + 10;

        const labelY = Math.max(
            0,
            roi.y - labelHeight
        );

        advancedCtx.fillStyle = color;

        advancedCtx.fillRect(
            roi.x,
            labelY,
            labelWidth,
            labelHeight
        );

        advancedCtx.fillStyle = "#ffffff";

        advancedCtx.fillText(
            name,
            roi.x + 6,
            labelY + fontSize + 1
        );

        advancedCtx.restore();
    }

    advancedCtx.restore();

    advancedCanvas.hidden = false;
    advancedCanvasPlaceholder.hidden = true;

    applyAdvancedCanvasTransform();
}

// -------------------- ADVANCED IMAGE ROTATION --------------------

advancedRotateBtn.addEventListener("click", () => {

    advancedRotation = (advancedRotation + 90) % 360;

    // Reset pan so the rotated image remains visible.
    advancedPanX = 0;
    advancedPanY = 0;

    renderAdvancedRoiCanvas();

    // Fit the rotated image into the available workspace.
    fitAdvancedCanvasToScreen();
});


function applyAdvancedCanvasTransform() {
    advancedCanvas.style.transform =
        `translate(${advancedPanX}px, ${advancedPanY}px) scale(${advancedZoom})`;

    advancedCanvas.style.transformOrigin = "top left";

    advancedZoomLevel.textContent =
        `${Math.round(advancedZoom * 100)}%`;
}

// -------------------- ADVANCED ZOOM CONTROLS --------------------

function setAdvancedZoom(newZoom) {
    advancedZoom = Math.min(
        ADVANCED_MAX_ZOOM,
        Math.max(ADVANCED_MIN_ZOOM, newZoom)
    );

    applyAdvancedCanvasTransform();
}

advancedZoomInBtn.addEventListener("click", () => {
    setAdvancedZoom(advancedZoom + ADVANCED_ZOOM_STEP);
});

advancedZoomOutBtn.addEventListener("click", () => {
    setAdvancedZoom(advancedZoom - ADVANCED_ZOOM_STEP);
});


// -------------------- FIT AND ACTUAL SIZE --------------------

function fitAdvancedCanvasToScreen() {
    if (!referenceImage || !referenceImage.complete) return;

    const containerWidth = advancedCanvasContainer.clientWidth;
    const containerHeight = advancedCanvasContainer.clientHeight;

    const imageWidth = advancedCanvas.width;
    const imageHeight = advancedCanvas.height;

    const scaleX = containerWidth / imageWidth;
    const scaleY = containerHeight / imageHeight;

    advancedZoom = Math.min(scaleX, scaleY);

    advancedPanX =
        (containerWidth - imageWidth * advancedZoom) / 2;

    advancedPanY =
        (containerHeight - imageHeight * advancedZoom) / 2;

    applyAdvancedCanvasTransform();
}

function setAdvancedActualSize() {
    advancedZoom = 1;
    advancedPanX = 0;
    advancedPanY = 0;

    applyAdvancedCanvasTransform();
}

advancedFitScreenBtn.addEventListener("click", () => {
    fitAdvancedCanvasToScreen();
});

advancedActualSizeBtn.addEventListener("click", () => {
    setAdvancedActualSize();
});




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

    // Save updated selection state.
    saveCurrentAreaState();

    renderInspectionRoiCanvas();
    updateInspectionButton();
});


selectAllInspectionRoisBtn.addEventListener("click", () => {
    Object.keys(rois).forEach(name => {
        selectedInspectionRois.add(name);
    });

    // Save updated selection state.
    saveCurrentAreaState();

    renderInspectionRoiCanvas();
    updateInspectionButton();
});


clearInspectionRoisBtn.addEventListener("click", () => {
    selectedInspectionRois.clear();

    // Save updated selection state.
    saveCurrentAreaState();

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
            // Open the custom dialog to get the ROI name.
            const name = await showRoiNameDialog({
                mode: "add"
            });

            // Save only if the user confirms the dialog.
            // The dialog itself validates empty and duplicate names.
            if (name !== null) {
                rois[name] = {
                    x: Math.round(x),
                    y: Math.round(y),
                    width: Math.round(width),
                    height: Math.round(height)
                };

                selectedRoi = name;

                renderRoiList();
                updateRoiActions();
                updateSaveButton();
            }
        }
    }

    // Reset pointer and interaction state.
    interactionStart = null;
    interactionRoi = null;
    interactionOriginal = null;
    dragStart = null;
    dragEnd = null;

    // Refresh the canvas and UI.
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

    renderAdvancedRoiList();
    renderAdvancedRoiCanvas();

    updateAdvancedRoiActions();
    updateInspectionButton();

}

function renderAdvancedRoiList() {
    const advancedRoiList = document.getElementById("advancedRoiList");
    const advancedRoiCount = document.getElementById("advancedRoiCount");

    advancedRoiList.replaceChildren();

    const entries = Object.entries(rois);

    advancedRoiCount.textContent =
        `${entries.length} ROI${entries.length === 1 ? "" : "s"}`;

    if (entries.length === 0) {
        const empty = document.createElement("div");
        empty.className = "empty-state";
        empty.textContent = "No ROIs available.";
        advancedRoiList.appendChild(empty);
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
            renderAdvancedRoiList();
            renderCanvas();
            renderAdvancedRoiCanvas();
        }

        item.addEventListener("click", selectThisRoi);

        item.addEventListener("keydown", (event) => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                selectThisRoi();
            }
        });

        advancedRoiList.appendChild(item);
    });

    updateAdvancedRoiActions();
}

function updateAdvancedRoiActions() {
    const hasSelection =
        selectedRoi !== null &&
        Object.prototype.hasOwnProperty.call(rois, selectedRoi);

    const hasRois = Object.keys(rois).length > 0;

    advancedRenameRoiBtn.disabled = !hasSelection;
    advancedDeleteRoiBtn.disabled = !hasSelection;
    advancedSaveRoisBtn.disabled =
        !referenceImage || !hasUnsavedChanges() || !hasRois;
}


// -------------------- LOAD EXISTING ROIS --------------------
async function loadRois() {
    try {
        const response = await fetch(getAreaApiUrl("/api/rois"));

        if (!response.ok) {
            throw new Error("Failed to load ROIs");
        }

        const data = await response.json();

        rois = data.rois || data || {};
        savedRoisSnapshot = JSON.stringify(rois);

        selectedRoi = null;

        renderRoiList();
        renderCanvas();
        renderInspectionRoiCanvas();

        updateSaveButton();
        updateInspectionButton();

        saveCurrentAreaState();

    } catch (error) {
        console.error("Error loading ROIs:", error);
        showToast("Unable to load saved ROIs.", true);
    }
}

// // -------------------- REFERENCE IMAGE UPLOAD --------------------

// referenceInput.addEventListener("change", async () => {
//     const file = referenceInput.files[0];

//     if (!file) {
//         return;
//     }

//     if (!file.type.startsWith("image/")) {
//         showToast("Please select a valid image file.", true);
//         referenceInput.value = "";
//         return;
//     }

//     if (!currentAreaId) {
//         showToast("Please select a PCB area first.", true);
//         referenceInput.value = "";
//         return;
//     }

//     const formData = new FormData();

//     formData.append("reference", file);
//     formData.append("area_id", currentAreaId);

//     try {
//         showToast("Uploading reference image...");

//         // Correct API call: URL and POST options are separate.
//         const response = await fetch(
//             getAreaApiUrl("/api/reference"),
//             {
//                 method: "POST",
//                 body: formData
//             }
//         );

//         const result = await response.json();

//         if (!response.ok) {
//             throw new Error(
//                 result.error || "Reference image upload failed."
//             );
//         }

//         // Reload the saved reference image for the current area.
//         await loadReferenceImage();

//         // Save the updated area configuration.
//         saveCurrentAreaState();

//         // Refresh area status cards.
//         renderAreaList();

//         showToast("Reference image uploaded successfully.");

//     } catch (error) {
//         console.error("Reference image upload error:", error);

//         showToast(
//             error.message || "Failed to upload reference image.",
//             true
//         );

//     } finally {
//         referenceInput.value = "";
//     }
// });

// -------------------- REFERENCE IMAGE UPLOAD --------------------

referenceInput.addEventListener("change", () => {
    const file = referenceInput.files[0];

    if (!file) {
        return;
    }

    if (!file.type.startsWith("image/")) {
        showToast("Please select a valid image file.", true);
        referenceInput.value = "";
        return;
    }

    if (!currentAreaId) {
        showToast("Please select a PCB area first.", true);
        referenceInput.value = "";
        return;
    }

    referenceInfo.textContent =
        `Selected file: ${file.name}. Click Save Reference Image to upload it to this PCB area.`;
});

async function uploadReferenceImage() {
    const file = referenceInput.files[0];

    if (!file) {
        showToast("Choose a reference image first.", true);
        return;
    }

    if (!currentAreaId) {
        showToast("Please select a PCB area first.", true);
        return;
    }

    if (!file.type.startsWith("image/")) {
        showToast("Please select a valid image file.", true);
        referenceInput.value = "";
        return;
    }

    const formData = new FormData();

    formData.append("reference", file);
    formData.append("area_id", currentAreaId);

    const saveButtons = [
        uploadReferenceInspectionBtn,
        uploadReferenceManageBtn
    ].filter(Boolean);

    saveButtons.forEach(button => {
        button.disabled = true;
        button.dataset.originalText = button.textContent.trim();
        button.textContent = "Uploading...";
    });

    try {
        showToast("Uploading reference image...");

        const response = await fetch(
            getAreaApiUrl("/api/reference"),
            {
                method: "POST",
                body: formData
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error || "Reference image upload failed."
            );
        }

        await loadReferenceImage();

        saveCurrentAreaState();
        renderAreaList();

        showToast("Reference image uploaded successfully.");

    } catch (error) {
        console.error("Reference image upload error:", error);

        showToast(
            error.message || "Failed to upload reference image.",
            true
        );

    } finally {
        referenceInput.value = "";

        saveButtons.forEach(button => {
            button.disabled = false;

            button.textContent =
                button.dataset.originalText || "Save Reference Image";

            delete button.dataset.originalText;
        });
    }
}

// Save button in Select Inspection ROIs tab
if (uploadReferenceInspectionBtn) {
    uploadReferenceInspectionBtn.addEventListener(
        "click",
        uploadReferenceImage
    );
}

// Save button in Manage ROIs tab
if (uploadReferenceManageBtn) {
    uploadReferenceManageBtn.addEventListener(
        "click",
        uploadReferenceImage
    );
}



async function loadReferenceImage() {
    const result = await apiRequest(
        getAreaApiUrl("/api/reference")
    );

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
    renderAdvancedRoiCanvas();
    updateSaveButton();
    updateInspectionButton();
    saveCurrentAreaState();

    return image;
}

/* -------------------- RENAME ROI -------------------- */

renameRoiBtn.addEventListener("click", async () => {
    if (!selectedRoi || !rois[selectedRoi]) {
        return;
    }

    const previousName = selectedRoi;

    const newName = await showRoiNameDialog({
        mode: "rename",
        initialName: previousName,
        previousName
    });

    if (newName === null || !rois[previousName]) {
        return;
    }

    if (newName === previousName) {
        return;
    }

    const roi = rois[previousName];

    delete rois[previousName];
    rois[newName] = roi;

    if (selectedInspectionRois.has(previousName)) {
        selectedInspectionRois.delete(previousName);
        selectedInspectionRois.add(newName);
    }

    if (activeInspectionRois.has(previousName)) {
        activeInspectionRois.delete(previousName);
        activeInspectionRois.add(newName);
    }

    selectedRoi = newName;

    renderRoiList();
    renderCanvas();
    renderInspectionRoiCanvas();
    updateRoiActions();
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
        const data = await apiRequest(
            getAreaApiUrl("/api/rois"),
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(rois)
            }
        );

        rois = {};

        for (const [name, roi] of Object.entries(data.rois)) {
            rois[name] = cloneRoi(roi);
        }

        savedRoisSnapshot = JSON.stringify(rois);

        // Save the updated configuration for the current PCB area.
        saveCurrentAreaState();

        renderRoiList();
        renderCanvas();
        renderInspectionRoiCanvas();

        showToast("ROIs saved successfully.");

    } catch (error) {
        console.error("ROI save error:", error);
        showToast(error.message, true);

    } finally {
        updateSaveButton();
        updateInspectionButton();
    }
});


// -------------------- ADVANCED RENAME ROI --------------------

advancedRenameRoiBtn.addEventListener("click", async () => {
    if (!selectedRoi || !rois[selectedRoi]) {
        return;
    }

    const previousName = selectedRoi;

    const newName = await showRoiNameDialog({
        mode: "rename",
        initialName: previousName,
        previousName
    });

    if (newName === null || !rois[previousName]) {
        return;
    }

    if (newName === previousName) {
        return;
    }

    const roi = rois[previousName];

    delete rois[previousName];
    rois[newName] = roi;

    if (selectedInspectionRois.has(previousName)) {
        selectedInspectionRois.delete(previousName);
        selectedInspectionRois.add(newName);
    }

    if (activeInspectionRois.has(previousName)) {
        activeInspectionRois.delete(previousName);
        activeInspectionRois.add(newName);
    }

    selectedRoi = newName;

    // Update the current area's in-memory configuration.
    saveCurrentAreaState();

    renderRoiList();
    renderCanvas();
    renderInspectionRoiCanvas();

    updateRoiActions();
    updateSaveButton();
    updateInspectionButton();

    showToast("ROI renamed. Click Save all ROIs.");
});

// -------------------- ADVANCED DELETE ROI --------------------

advancedDeleteRoiBtn.addEventListener("click", () => {
    if (!selectedRoi || !rois[selectedRoi]) {
        return;
    }

    if (!confirm(`Delete ROI "${selectedRoi}"?`)) {
        return;
    }

    delete rois[selectedRoi];

    selectedInspectionRois.delete(selectedRoi);
    activeInspectionRois.delete(selectedRoi);

    selectedRoi = null;

    renderRoiList();
    renderCanvas();
    updateSaveButton();
    updateInspectionButton();

    showToast("ROI deleted from editor. Click Save all ROIs.");
});

// -------------------- ADVANCED SAVE ROIS --------------------

advancedSaveRoisBtn.addEventListener("click", async () => {
    advancedSaveRoisBtn.disabled = true;

    try {
        const data = await apiRequest(
            getAreaApiUrl("/api/rois"),
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(rois)
            }
        );

        rois = {};

        for (const [name, roi] of Object.entries(data.rois)) {
            rois[name] = cloneRoi(roi);
        }

        savedRoisSnapshot = JSON.stringify(rois);

        // Save the updated state for the selected PCB area.
        saveCurrentAreaState();

        renderRoiList();
        renderCanvas();
        renderInspectionRoiCanvas();
        renderAdvancedRoiCanvas();

        showToast("ROIs saved successfully.");

    } catch (error) {
        console.error("Advanced ROI save error:", error);
        showToast(error.message, true);

    } finally {
        updateSaveButton();
        updateInspectionButton();
        updateAdvancedRoiActions();
    }
});

// -------------------- FIVE PCB TEST IMAGE SELECTION --------------------

testInputs.forEach((input, index) => {

    if (!input) {
        console.error(`Test image input ${index + 1} not found.`);
        return;
    }

    input.addEventListener("change", () => {

        const file = input.files[0];
        const infoElement = testInfos[index];

        if (file && !file.type.startsWith("image/")) {
            showToast(
                `Please select a valid image for PCB Area ${index + 1}.`,
                true
            );

            input.value = "";

            if (infoElement) {
                infoElement.textContent = "No test image selected.";
            }

            updateInspectionButton();
            return;
        }

        if (infoElement) {
            infoElement.textContent = file
                ? `Selected: ${file.name} (${(file.size / (1024 * 1024)).toFixed(2)} MB)`
                : "No test image selected.";
        }

        // Hide previous inspection results when an image changes.
        resultsSection.hidden = true;
        inspectionError.hidden = true;

        updateInspectionButton();
    });
});




// -------------------- RENDER FIVE-AREA INSPECTION RESULTS --------------------

function renderAreaResults(data) {

    // Update overall inspection status.
    overallStatus.textContent = data.overall_status;
    overallBadge.textContent = data.overall_status;

    overallBadge.className =
        "badge " +
        (data.overall_status === "PASS" ? "pass" : "fail");

    resultSummaryText.textContent =
        `${data.passed_areas} of ${data.total_areas} PCB areas passed. ` +
        `${data.failed_areas} PCB areas failed.`;

    // Clear previous results.
    areaResultsContainer.replaceChildren();

    let totalPassedRois = 0;
    let totalFailedRois = 0;

    // Create one result card for each PCB area.
    PCB_AREAS.forEach((area, index) => {

        const backendAreaId = `area_${index + 1}`;
        const areaData = data.areas?.[backendAreaId];

        const card = document.createElement("div");
        card.className = "area-result-card";

        // Area heading.
        const heading = document.createElement("h3");
        heading.textContent = area.name;

        // Area status.
        const status = document.createElement("span");
        status.className =
            `status-pill ${areaData?.status === "PASS" ? "pass" : "fail"}`;

        status.textContent = areaData?.status || "FAIL";

        const header = document.createElement("div");
        header.className = "area-result-header";
        header.append(heading, status);

        card.appendChild(header);

        if (!areaData) {
            const error = document.createElement("p");
            error.textContent = "No inspection result returned for this area.";
            card.appendChild(error);

            areaResultsContainer.appendChild(card);
            return;
        }

        // ROI results.
        const roiResults = areaData.results || [];

        const table = document.createElement("table");

        const thead = document.createElement("thead");
        const headerRow = document.createElement("tr");

        ["ROI Name", "Status", "Score", "Details"].forEach(label => {
            const th = document.createElement("th");
            th.textContent = label;
            headerRow.appendChild(th);
        });

        thead.appendChild(headerRow);
        table.appendChild(thead);

        const tbody = document.createElement("tbody");

        roiResults.forEach(item => {

            if (item.status === "PASS") {
                totalPassedRois++;
            } else {
                totalFailedRois++;
            }

            const row = document.createElement("tr");

            const nameCell = document.createElement("td");
            nameCell.textContent = item.name || "Unnamed ROI";

            const statusCell = document.createElement("td");
            const roiStatus = document.createElement("span");

            let statusClass = "fail";

            if (item.status === "PASS") {
                statusClass = "pass";
            } else if (item.status === "INVALID ROI") {
                statusClass = "invalid";
            }

            roiStatus.className = `status-pill ${statusClass}`;
            roiStatus.textContent = item.status || "FAIL";

            statusCell.appendChild(roiStatus);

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

            tbody.appendChild(row);
        });

        table.appendChild(tbody);
        card.appendChild(table);

        // Annotated inspection image.
        if (areaData.annotated_image) {

            const imageTitle = document.createElement("h4");
            imageTitle.textContent = "Inspection Result Image";

            const image = document.createElement("img");

            image.src =
                `${areaData.annotated_image}?t=${Date.now()}`;

            image.alt = `${area.name} inspection result`;

            image.className = "area-result-image";

            image.style.maxWidth = "100%";
            image.style.height = "auto";

            card.append(imageTitle, image);
        }

        areaResultsContainer.appendChild(card);
    });

    // Update total ROI summary.
    areaResultCounts.textContent =
        `${totalPassedRois} ROI(s) passed · ` +
        `${totalFailedRois} ROI(s) failed or invalid.`;

    // Display results.
    resultsSection.hidden = false;

    resultsSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

// -------------------- RUN FIVE-AREA INSPECTION --------------------

async function runInspection() {

    if (isInspecting) return;

    // Validate all five PCB areas.
    const formData = new FormData();
    const selectedRoisByArea = {};

    for (let i = 0; i < PCB_AREAS.length; i++) {

        const area = PCB_AREAS[i];
        const config = areaConfigurations[area.id];
        const file = testInputs[i]?.files?.[0];

        // Backend uses area_1, area_2 ... area_5.
        const backendAreaId = `area_${i + 1}`;

        if (!config.referenceImage) {
            showToast(`${area.name}: Reference image is missing.`, true);
            return;
        }

        if (!file) {
            showToast(`${area.name}: Test image is missing.`, true);
            return;
        }

        if (JSON.stringify(config.rois) !== config.savedRoisSnapshot) {
            showToast(`${area.name}: Please save ROI changes first.`, true);
            return;
        }

        if (Object.keys(config.rois).length === 0) {
            showToast(`${area.name}: No ROIs configured.`, true);
            return;
        }

        if (config.activeInspectionRois.size === 0) {
            showToast(`${area.name}: No active inspection ROIs.`, true);
            return;
        }

        // Attach the test image using the backend's expected field name.
        formData.append(backendAreaId, file);

        // Attach active ROIs for this area.
        selectedRoisByArea[backendAreaId] = [
            ...config.activeInspectionRois
        ];
    }

    // Send selected ROIs as a dictionary.
    formData.append(
        "selected_rois",
        JSON.stringify(selectedRoisByArea)
    );

    // Start inspection.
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

        // We will add the five-area results rendering in Step 6.
        // console.log("Five-area inspection response:", data);

        // showToast("Inspection completed successfully.");
        // Display individual PCB area results.
        console.log("Five-area inspection response:", data);

        renderAreaResults(data);

        showToast(
            `Inspection completed: ${data.overall_status}`,
            data.overall_status !== "PASS"
        );

    } catch (error) {

        console.error("Inspection error:", error);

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

    // Save the updated ROI state for the current PCB area.
    saveCurrentAreaState();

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

    // Save the updated ROI state for the current PCB area.
    saveCurrentAreaState();

    renderInspectionRoiCanvas();
    updateInspectionButton();

    alert(
        `Successfully deactivated ${roisToDeactivate.length} ROI(s).`
    );
});

// -------------------- INITIALIZATION --------------------

async function initialize() {
    setMode("select");
    setActiveTab("inspection");

    // Render all five PCB areas.
    renderAreaList();

    // Automatically select the first PCB area.
    await selectPCBarea(PCB_AREAS[0].id);

    updateSaveButton();
    updateInspectionButton();

    console.log("PCB Vision frontend initialized.");
}

initialize();

// -------------------- MOUSE WHEEL ZOOM --------------------

advancedCanvasContainer.addEventListener("wheel", (event) => {
    event.preventDefault();

    const zoomFactor = event.deltaY < 0 ? 1.1 : 0.9;

    const rect = advancedCanvasContainer.getBoundingClientRect();

    const mouseX = event.clientX - rect.left;
    const mouseY = event.clientY - rect.top;

    const imageX = (mouseX - advancedPanX) / advancedZoom;
    const imageY = (mouseY - advancedPanY) / advancedZoom;

    const newZoom = Math.min(
        ADVANCED_MAX_ZOOM,
        Math.max(ADVANCED_MIN_ZOOM, advancedZoom * zoomFactor)
    );

    // Keep the point under the mouse stationary while zooming.
    advancedPanX = mouseX - imageX * newZoom;
    advancedPanY = mouseY - imageY * newZoom;

    advancedZoom = newZoom;

    applyAdvancedCanvasTransform();
}, { passive: false });

// -------------------- ADVANCED PAN MODE --------------------

advancedPanBtn.addEventListener("click", () => {
    advancedPanMode = true;

    advancedPanBtn.classList.add("primary");
    advancedDrawRoiBtn.classList.remove("primary");

    advancedCanvas.style.cursor = "grab";
});

advancedDrawRoiBtn.addEventListener("click", () => {
    advancedPanMode = false;

    advancedDrawRoiBtn.classList.add("primary");
    advancedPanBtn.classList.remove("primary");

    advancedCanvas.style.cursor = "crosshair";
});

// -------------------- ADVANCED CANVAS DRAG TO PAN --------------------

advancedCanvasContainer.addEventListener("pointerdown", (event) => {
    const shouldPan = advancedPanMode || advancedSpacePressed;

    if (!shouldPan || event.button !== 0) return;

    advancedIsPanning = true;

    advancedPanStartX = event.clientX - advancedPanX;
    advancedPanStartY = event.clientY - advancedPanY;

    advancedCanvas.style.cursor = "grabbing";

    advancedCanvasContainer.setPointerCapture(event.pointerId);
});

advancedCanvasContainer.addEventListener("pointermove", (event) => {
    if (!advancedIsPanning) return;

    advancedPanX = event.clientX - advancedPanStartX;
    advancedPanY = event.clientY - advancedPanStartY;

    applyAdvancedCanvasTransform();
});

function stopAdvancedPanning() {
    if (!advancedIsPanning) return;

    advancedIsPanning = false;

    advancedCanvas.style.cursor =
        advancedPanMode ? "grab" : "crosshair";
}

advancedCanvasContainer.addEventListener("pointerup", stopAdvancedPanning);
advancedCanvasContainer.addEventListener("pointercancel", stopAdvancedPanning);

// -------------------- SPACEBAR PAN SHORTCUT --------------------

document.addEventListener("keydown", (event) => {
    if (event.code === "Space" && advancedRoiEditor && !advancedRoiEditor.hidden) {
        if (
            event.target.tagName === "INPUT" ||
            event.target.tagName === "TEXTAREA"
        ) return;

        event.preventDefault();
        advancedSpacePressed = true;

        if (!advancedPanMode) {
            advancedCanvas.style.cursor = "grab";
        }
    }
});

document.addEventListener("keyup", (event) => {
    if (event.code === "Space") {
        advancedSpacePressed = false;

        if (!advancedIsPanning) {
            advancedCanvas.style.cursor =
                advancedPanMode ? "grab" : "crosshair";
        }
    }
});

// -------------------- INITIALIZE PCB AREAS --------------------

renderAreaList();
updateAreaNavigation();
