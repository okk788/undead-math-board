import re
with open("D:/手写备忘录开发/www/index.html","r",encoding="utf-8") as f:
    h=f.read()

# Add cursor functions before redraw()
cursor = """let cursorX=-100,cursorY=-100;
function drawCursor(){
  if(mode!=='eraser')return;
  const d=window.devicePixelRatio||1;
  gctx.save();
  gctx.setTransform(1,0,0,1,0,0);
  gctx.scale(d,d);
  gctx.beginPath();
  gctx.arc(cursorX,cursorY,lineSize*3/2,0,Math.PI*2);
  gctx.strokeStyle='rgba(139,100,43,0.5)';
  gctx.lineWidth=1.5;
  gctx.stroke();
  gctx.fillStyle='rgba(200,170,120,0.15)';
  gctx.fill();
  gctx.restore();
}
function redrawGrid(){drawGrid();drawCursor();}
"""
h = h.replace('function redraw(){', cursor + 'function redraw(){')

# redrawAll includes cursor
h = h.replace('function redrawAll(){redraw();drawGrid()}',
  'function redrawAll(){redraw();drawGrid();drawCursor()}')

# Standalone drawGrid -> redrawGrid
h = h.replace('drawGrid();\n function', 'redrawGrid();\n function')
h = h.replace('drawGrid();\r\n function', 'redrawGrid();\r\n function')

# Track cursor in onMove - add before if(!drawing)
old_move = "if(!drawing)return;"
new_move = "cursorX=(e.touches?e.touches[0].clientX:e.clientX)-canvas.getBoundingClientRect().left;\n cursorY=(e.touches?e.touches[0].clientY:e.clientY)-canvas.getBoundingClientRect().top;\n if(mode==='eraser')drawCursor();\n if(!drawing)return;"
h = h.replace(old_move, new_move)

# Track cursor in onDown - add before drawing=true
old_down = "drawing=true;"
new_down = "cursorX=(e.touches?e.touches[0].clientX:e.clientX)-canvas.getBoundingClientRect().left;\n cursorY=(e.touches?e.touches[0].clientY:e.clientY)-canvas.getBoundingClientRect().top;\n if(mode==='eraser')drawCursor();\n drawing=true;"
h = h.replace(old_down, new_down)

# Hide cursor on mouseleave
old_leave = "canvas.addEventListener('mouseleave',onUp);"
new_leave = "canvas.addEventListener('mouseleave',(e)=>{onUp(e);cursorX=-100;cursorY=-100;redrawGrid();});"
h = h.replace(old_leave, new_leave)

# Redraw cursor on mode switch
old_setmode = "function setMode(m){"
new_setmode = "function setMode(m){if(m!==mode){cursorX=-100;cursorY=-100;}"
h = h.replace(old_setmode, new_setmode)

# Redraw cursor on size change
old_size = "sizeSlider.oninput=()=>{lineSize=parseInt(sizeSlider.value)};"
new_size = "sizeSlider.oninput=()=>{lineSize=parseInt(sizeSlider.value);if(mode==='eraser')redrawGrid();};"
h = h.replace(old_size, new_size)

with open("D:/手写备忘录开发/www/index.html","w",encoding="utf-8") as f:
    f.write(h)
print("done")
