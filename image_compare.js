let selectedImages = [];
let baseImageWidth = 0;
let baseImageHeight = 0;
let selectedColumns = [];
let currentBeforeColName = "";
let currentAfterColName = "";
let popupImageZoom = 1;
let panX = 0, panY = 0;
let isPanning = false;
let startX = 0, startY = 0;

document.addEventListener("DOMContentLoaded", function () {
    const table = document.getElementById("imageTable");
    const thead = table.querySelector("thead");
    const tbody = table.querySelector("tbody");
    const buttonContainer = document.getElementById("buttonContainer");
    const columnToggleControls = document.getElementById("columnToggleControls");
    const comparisonPopup = document.getElementById("comparisonPopup");
    const overlay = document.getElementById("overlay");
    const beforeImage = document.getElementById("beforeImage");
    const afterImage = document.getElementById("afterImage");
    const slider = document.getElementById("slider");
    const closePopupBtn = document.getElementById("closePopupBtn");
    const zoomInBtn = document.getElementById("zoomInBtn");
    const zoomOutBtn = document.getElementById("zoomOutBtn");
    const zoomResetBtn = document.getElementById("zoomResetBtn");
    let zoomLevel = 100;
    let imageZoom = 1; // 1 = 100%

    const popupImageNamesL = document.getElementById("popupImageNames-l");
    const popupImageNamesR = document.getElementById("popupImageNames-r");
    const popupImageWrapper = document.querySelector('.popup .image-wrapper');

    // --- JSON loading ---
    const jsonPath = () => {
        const urlParams = new URLSearchParams(window.location.search);
        let jsonFP = urlParams.get('jsonFile');
        return `json/${jsonFP}`;
    };

    const jsonData = () => fetch(jsonPath()).then(res => res.json());

    // --- Table and controls ---
    jsonData().then(data => {
        let firstKey = null;
        for (const key of Object.keys(data.pairs)) {
            if (!firstKey) firstKey = key;
            const button = document.createElement("button");
            button.type = 'button';
            button.textContent = key;
            button.onclick = () => ShowTable(key, data);
            buttonContainer.appendChild(button);
        }
        if (firstKey) ShowTable(firstKey, data);
    }).catch(err => {
        buttonContainer.innerHTML = "<span style='color:red'>Failed to load data.</span>";
    });

    // --- Responsive slider width ---
    function setSliderWidthToImage() {
        if (beforeImage && slider) {
            if (!beforeImage.complete) {
                beforeImage.onload = setSliderWidthToImage;
                return;
            }
            const style = window.getComputedStyle(beforeImage);
            const width = parseFloat(style.width);
            if (width > 0) {
                slider.style.width = width + "px";
            }
        }
    }

    window.addEventListener("resize", function() {
        if (comparisonPopup.style.display === "block") {
            setSliderWidthToImage();
        }
    });

    // --- Column toggle controls ---
    function createColumnToggles(headers) {
        columnToggleControls.innerHTML = "";
        headers.forEach((header, idx) => {
            const label = document.createElement("label");
            const checkbox = document.createElement("input");
            checkbox.type = "checkbox";
            checkbox.checked = true;
            checkbox.setAttribute("aria-label", `Toggle column ${header}`);
            checkbox.onchange = () => toggleColumn(idx);
            label.appendChild(checkbox);
            label.appendChild(document.createTextNode(" " + header));
            columnToggleControls.appendChild(label);
            columnToggleControls.appendChild(document.createTextNode(" "));
        });
    }

    function toggleColumn(colIndex) {
        const th = table.querySelector(`thead tr th:nth-child(${colIndex + 1})`);
        if (th) th.style.display = (th.style.display === "none") ? "" : "none";
        table.querySelectorAll(`tbody tr`).forEach(row => {
            const cell = row.querySelector(`td:nth-child(${colIndex + 1})`);
            if (cell) cell.style.display = (cell.style.display === "none") ? "" : "none";
        });
    }

    // --- Image name/path toggle control ---
    function createImageNameToggle() {
        let toggleDiv = document.getElementById("imageNameToggleControl");
        if (!toggleDiv) {
            toggleDiv = document.createElement("div");
            toggleDiv.id = "imageNameToggleControl";
            columnToggleControls.parentNode.insertBefore(toggleDiv, columnToggleControls.nextSibling);
        }
        toggleDiv.innerHTML = "";
        const label = document.createElement("label");
        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.id = "toggleImageNamesCheckbox";
        checkbox.checked = false;
        checkbox.onchange = toggleImageNames;
        label.appendChild(checkbox);
        label.appendChild(document.createTextNode(" Show image names/paths"));
        toggleDiv.appendChild(label);
    }

    function toggleImageNames() {
        const show = document.getElementById("toggleImageNamesCheckbox").checked;
        document.querySelectorAll(".img-name").forEach(div => {
            div.style.display = show ? "" : "none";
        });
    }

    function ShowTable(action, data) {
        thead.innerHTML = "";
        tbody.innerHTML = "";
        selectedImages = [];
        selectedColumns = [];
        const dataset = data.pairs[action];
        const dataset_len = Object.keys(dataset).length;
        const image_list_length = Object.keys(dataset[0]).length;
        const headers = data.columns;

        // Header
        const headerRow = document.createElement("tr");
        headers.forEach(header => {
            let th = document.createElement("th");
            th.textContent = header;
            headerRow.appendChild(th);
        });
        thead.appendChild(headerRow);

        // Column toggles
        createColumnToggles(headers);

        // Image name/path toggle
        createImageNameToggle();

        // Body
        for (let i = 0; i < dataset_len; i++) {
            let row = document.createElement("tr");
            let image_list = dataset[i];
            for (let j = 0; j < image_list_length; j++) {
                let path_to_files = data.root_path[j];
                let cell = document.createElement("td");
                let img = document.createElement("img");
                let img_name = document.createElement('div');
                img_name.textContent = `${image_list[j]}`;
                img_name.className = "img-name";
                img_name.style.display = "none"; // Hide by default
                let img_path = `${path_to_files}/${image_list[j]}`;
                img.src = img_path;
                img.alt = image_list[j];
                img.loading = "lazy"; // Lazy loading
                img.onclick = () => selectImage(img, img_path, j, headers);
                cell.appendChild(img);
                cell.appendChild(img_name);
                row.appendChild(cell);
            }
            tbody.appendChild(row);
        }
    }

    // --- Image selection and comparison ---
    function selectImage(imgElement, imgPath, colIndex, columns) {
        if (selectedImages.length < 2 || selectedImages.includes(imgPath)) {
            imgElement.classList.toggle("selected");
            const index = selectedImages.indexOf(imgPath);
            if (index > -1) {
                selectedImages.splice(index, 1);
                selectedColumns.splice(index, 1);
            } else {
                selectedImages.push(imgPath);
                selectedColumns.push(colIndex);
            }
        }
        if (selectedImages.length === 2) {
            showComparison(
                selectedImages[0],
                selectedImages[1],
                columns[selectedColumns[0]],
                columns[selectedColumns[1]]
            );
        }
    }

    // --- Popup image names logic ---
    function updatePopupImageNames() {
        popupImageNamesL.innerHTML = `<span>Left: ${currentAfterColName}</span>`;
        popupImageNamesR.innerHTML = `<span>Right: ${currentBeforeColName}</span>`;
        popupImageNamesL.style.opacity = `${slider.value / 100}`;
        popupImageNamesR.style.opacity = `${1 - slider.value / 100}`;
    }

    // --- Clamp pan to image borders ---
    function clampPan() {
        const wrapper = popupImageWrapper;
        const img = beforeImage;
        if (!wrapper || !isImageLoaded(img)) return;

        const imgWidth = img.naturalWidth * popupImageZoom;
        const imgHeight = img.naturalHeight * popupImageZoom;
        const wrapperWidth = wrapper.offsetWidth;
        const wrapperHeight = wrapper.offsetHeight;

        if (imgWidth > wrapperWidth) {
            const maxPanX = (imgWidth - wrapperWidth) / 2;
            panX = Math.max(-maxPanX, Math.min(maxPanX, panX));
        } else {
            panX = 0;
        }
        if (imgHeight > wrapperHeight) {
            const maxPanY = (imgHeight - wrapperHeight) / 2;
            panY = Math.max(-maxPanY, Math.min(maxPanY, panY));
        } else {
            panY = 0;
        }
    }

    // --- Apply popup zoom and pan ---
    function applyPopupImageZoom() {
        const transform = `translate(${panX}px, ${panY}px) scale(${popupImageZoom})`;
        beforeImage.style.transform = transform;
        afterImage.style.transform = transform;
    }

    // --- Reset popup zoom and pan ---
    function resetPopupPanZoom() {
        popupImageZoom = 1;
        panX = 0;
        panY = 0;
        applyPopupImageZoom();
    }

    // --- Show popup and reset pan/zoom ---
    function showComparison(before, after, beforeColName, afterColName) {
        // alert(`${baseImageHeight}px - ${baseImageWidth}px`)
        // const wrappers = document.querySelectorAll(".image-wrapper");
        popupImageWrapper.style.width = `70vw`;
        popupImageWrapper.style.maxWidth = `70vw`;
        popupImageWrapper.style.height = `70vh`;
        
        beforeImage.src = before;
        afterImage.src = after;
        slider.value = 50;
        afterImage.style.clipPath = `inset(0 ${100 - slider.value}% 0 0)`;
        comparisonPopup.style.display = "block";
        overlay.style.display = "block";
        document.body.classList.add("no-scroll");

        currentBeforeColName = beforeColName;
        currentAfterColName = afterColName;

        beforeImage.onload = function() {
            resetPopupPanZoom();
            setSliderWidthToImage();
        };
        if (beforeImage.complete && beforeImage.naturalWidth > 0) {
            resetPopupPanZoom();
            setSliderWidthToImage();
        }

        updatePopupImageNames();
    }

    // --- Hide popup and reset pan/zoom ---
    closePopupBtn.onclick = function() {
        comparisonPopup.style.display = "none";
        selectedImages = [];
        selectedColumns = [];
        document.querySelectorAll(".selected").forEach(img => img.classList.remove("selected"));
        overlay.style.display = "none";
        document.body.classList.remove("no-scroll");
        popupImageNamesL.style.opacity = "0";
        popupImageNamesR.style.opacity = "0";
        resetPopupPanZoom();
    };
    overlay.onclick = closePopupBtn.onclick;

    // --- Slider logic for both image and names ---
    slider.addEventListener("input", () => {
        afterImage.style.clipPath = `inset(0 ${100 - slider.value}% 0 0)`;
        updatePopupImageNames();
    });

    // --- Table zoom logic ---
    function applyZoom() {
        table.classList.forEach(cls => {
            if (cls.startsWith("table-zoom-")) table.classList.remove(cls);
        });
        zoomLevel = Math.max(25, Math.min(400, zoomLevel));
    }

    zoomInBtn.addEventListener("click", function() {
        zoomLevel += 10;
        applyZoom();
    });

    zoomOutBtn.addEventListener("click", function() {
        zoomLevel -= 10;
        applyZoom();
    });

    // --- Table image zoom logic ---
    function applyImageZoom() {
        const tableCells = document.querySelectorAll("#imageTable td");
        const wrappers = document.querySelectorAll(".image-wrapper");
        const images = document.querySelectorAll("#imageTable img");

        if (!baseImageWidth || !baseImageHeight) setBaseImageSize();

        if (imageZoom === 1) {
            table.style.tableLayout = "fixed";
            wrappers.forEach(wrapper => {
                wrapper.style.width = "";
                wrapper.style.maxWidth = "";
                wrapper.style.height = "";
            });
            images.forEach(img => {
                img.style.width = "";
                img.style.maxWidth = "";
                img.style.height = "";
            });
            tableCells.forEach(td => {
                td.style.width = "";
                td.style.maxWidth = "";
            });
        } else {
            table.style.tableLayout = "auto";
            const newWidth = (baseImageWidth || 320) * imageZoom;
            const newHeight = (baseImageHeight || 180) * imageZoom;
            wrappers.forEach(wrapper => {
                wrapper.style.width = `${newWidth}px`;
                wrapper.style.maxWidth = `${newWidth}px`;
                wrapper.style.height = `${newHeight}px`;
            });
            images.forEach(img => {
                img.style.width = `${newWidth}px`;
                img.style.maxWidth = `${newWidth}px`;
                img.style.height = `${newHeight}px`;
            });
            tableCells.forEach(td => {
                td.style.width = `${newWidth}px`;
                td.style.maxWidth = `${newWidth}px`;
            });
        }
    }

    zoomInBtn.addEventListener("click", function() {
        imageZoom = Math.min(4, imageZoom + 0.1); // up to 400%
        applyImageZoom();
    });

    zoomOutBtn.addEventListener("click", function() {
        imageZoom = Math.max(0.25, imageZoom - 0.1); // down to 25%
        applyImageZoom();
    });

    zoomResetBtn.addEventListener("click", function() {
        imageZoom = 1;
        applyImageZoom();
    });

    applyImageZoom();
    applyZoom();

    function setBaseImageSize() {
        const firstImg = document.querySelector("#imageTable img");
        if (firstImg) {
            if (!firstImg.complete) {
                firstImg.onload = setBaseImageSize;
                return;
            }
            baseImageWidth = firstImg.offsetWidth;
            baseImageHeight = firstImg.offsetHeight;
        }
    }

    // --- Mouse wheel zoom for popup images ---
    popupImageWrapper.addEventListener('wheel', function(e) {
        if (!isImageLoaded(beforeImage)) return;
        e.preventDefault();
        const delta = Math.sign(e.deltaY);
        if (delta < 0) {
            popupImageZoom = Math.min(4, popupImageZoom + 0.1);
        } else {
            popupImageZoom = Math.max(0.25, popupImageZoom - 0.1);
        }
        applyPopupImageZoom();
        updatePanDebug();
    }, { passive: false });

    popupImageWrapper.addEventListener('mousedown', function(e) {
        if (!isImageLoaded(beforeImage)) return;
        e.preventDefault();
        if (popupImageZoom <= 1) {
            panX = 0;
            panY = 0;
            return;
        }
        isPanning = true;
        startX = e.clientX - panX;
        startY = e.clientY - panY;
        popupImageWrapper.style.cursor = "grabbing";
        clampPan();
    });

    window.addEventListener('mousemove', function(e) {
        if (!isPanning) return;
        panX = e.clientX - startX;
        panY = e.clientY - startY;
        clampPan(); // <-- Clamp after pan
        applyPopupImageZoom();
        updatePanDebug();
    });

    window.addEventListener('mouseup', function() {
        isPanning = false;
        popupImageWrapper.style.cursor = "";
    });

    // Prevent image drag ghosting
    beforeImage.ondragstart = () => false;
    afterImage.ondragstart = () => false;

    // --- Reset pan/zoom on popup open/close ---
    resetPopupPanZoom();

    function isImageLoaded(img) {
        return img && img.complete && img.naturalWidth > 0 && img.naturalHeight > 0;
    }

    const panDebugDiv = document.getElementById("panDebugDiv");
    function updatePanDebug() {
        const wrapper = popupImageWrapper;
        const img = beforeImage;
        const imgWidth = img.naturalWidth * popupImageZoom;
        const imgHeight = img.naturalHeight * popupImageZoom;
        const wrapperWidth = wrapper.offsetWidth;
        const wrapperHeight = wrapper.offsetHeight;
        const maxPanX = (imgWidth - wrapperWidth) / (2 * popupImageZoom);
        const maxPanY = (imgHeight - wrapperHeight) / (2 * popupImageZoom);
        if (panDebugDiv) {
            panDebugDiv.textContent = `panX: ${panX.toFixed(1)}/${maxPanX.toFixed(1)}  panY: ${panY.toFixed(1)}/${maxPanY.toFixed(1)}  wrapper: ${wrapperWidth}x${wrapperHeight}  img: ${imgWidth.toFixed(1)}x${imgHeight.toFixed(1)}  ${popupImageZoom.toFixed(1)} `;
        }
    }
    updatePanDebug();
});