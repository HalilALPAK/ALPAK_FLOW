const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");

const saveBtn = document.getElementById("saveBtn");
const skipBtn = document.getElementById("skipBtn");
const deleteBtn = document.getElementById("deleteBtn");
const frameCounter = document.getElementById("frameCounter");

let video = document.createElement("video");
let frameIndex = 0;

let boxes = [];
let drawing = false;
let startX, startY;

let scale = 1;
let originX = 0;
let originY = 0;

let originalWidth, originalHeight;

/* ---------------- VIDEO LOAD ---------------- */

document.getElementById("videoInput").addEventListener("change", function(e){
    const file = e.target.files[0];
    video.src = URL.createObjectURL(file);
    video.load();
});

video.addEventListener("loadeddata", () => {
    originalWidth = video.videoWidth;
    originalHeight = video.videoHeight;

    canvas.width = originalWidth;
    canvas.height = originalHeight;

    frameIndex = 0;
    updateFrameCounter();
    drawFrame();
});

/* ---------------- DRAW ---------------- */

function drawFrame(){
    ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,canvas.width,canvas.height);

    ctx.setTransform(scale,0,0,scale,originX,originY);
    ctx.drawImage(video,0,0);

    ctx.strokeStyle = "red";
    ctx.lineWidth = 2/scale;

    boxes.forEach(box=>{
        ctx.strokeRect(box.x, box.y, box.w, box.h);
    });
}

/* ---------------- MOUSE DRAW ---------------- */

canvas.addEventListener("mousedown", e=>{
    drawing = true;
    const pos = getMousePos(e);
    startX = pos.x;
    startY = pos.y;
});

canvas.addEventListener("mouseup", e=>{
    if(!drawing) return;
    drawing = false;

    const pos = getMousePos(e);

    boxes.push({
        x: startX,
        y: startY,
        w: pos.x - startX,
        h: pos.y - startY
    });

    drawFrame();
});

function getMousePos(evt){
    const rect = canvas.getBoundingClientRect();

    const x = (evt.clientX - rect.left - originX) / scale;
    const y = (evt.clientY - rect.top - originY) / scale;

    return {x,y};
}

/* ---------------- ZOOM ---------------- */

canvas.addEventListener("wheel", e=>{
    e.preventDefault();

    const zoomIntensity = 0.1;
    const mouse = getMousePos(e);

    const wheel = e.deltaY < 0 ? 1 : -1;
    const zoom = Math.exp(wheel * zoomIntensity);

    originX -= mouse.x * scale * (zoom - 1);
    originY -= mouse.y * scale * (zoom - 1);

    scale *= zoom;

    drawFrame();
});

/* ---------------- BUTTONS ---------------- */

deleteBtn.onclick = ()=>{
    if(boxes.length > 0){
        boxes.pop();
        drawFrame();
    }
};

skipBtn.onclick = ()=>{
    boxes = [];
    nextFrame();
};

saveBtn.onclick = ()=>{
    if(boxes.length !== 0){
        saveFrame();
        saveLabel();
    }
    nextFrame();
};

/* ---------------- KEYBOARD ---------------- */

document.addEventListener("keydown", e=>{
    if(e.code === "Space"){
        e.preventDefault();
        skipBtn.click();
    }
    if(e.code === "Enter"){
        saveBtn.click();
    }
});

/* ---------------- FRAME CONTROL ---------------- */

function nextFrame(){
    frameIndex++;
    updateFrameCounter();

    video.currentTime += 1/5; // 5 FPS

    boxes = [];
    setTimeout(drawFrame,200);
}

function updateFrameCounter(){
    frameCounter.textContent = frameIndex;
}

/* ---------------- SAVE ---------------- */

function saveFrame(){
    const dataURL = canvas.toDataURL("image/png");

    fetch("/save-image", {
        method:"POST",
        headers:{ "Content-Type":"application/json"},
        body: JSON.stringify({
            image: dataURL,
            name: `frame_${frameIndex}.png`
        })
    });
}

function saveLabel(){
    let labelText = "";

    boxes.forEach(box=>{
        let x_center = (box.x + box.w/2) / originalWidth;
        let y_center = (box.y + box.h/2) / originalHeight;
        let w = box.w / originalWidth;
        let h = box.h / originalHeight;

        labelText += `0 ${x_center} ${y_center} ${w} ${h}\n`;
    });

    fetch("/save-label", {
        method:"POST",
        headers:{ "Content-Type":"application/json"},
        body: JSON.stringify({
            label: labelText,
            name: `frame_${frameIndex}.txt`
        })
    });
}
