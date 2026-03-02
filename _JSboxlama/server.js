const express = require("express");
const fs = require("fs");
const bodyParser = require("body-parser");

const app = express();
app.use(bodyParser.json({limit:"50mb"}));
app.use(express.static(__dirname));

if(!fs.existsSync("images")) fs.mkdirSync("images");
if(!fs.existsSync("labels")) fs.mkdirSync("labels");

app.post("/save-image",(req,res)=>{
    const base64Data = req.body.image.replace(/^data:image\/png;base64,/,"");
    fs.writeFileSync(`images/${req.body.name}`, base64Data, "base64");
    res.send("ok");
});

app.post("/save-label",(req,res)=>{
    fs.writeFileSync(`labels/${req.body.name}`, req.body.label);
    res.send("ok");
});

app.listen(3000,()=>console.log("Server running on http://localhost:3000"));
