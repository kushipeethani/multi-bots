import './WireframeDiamond.css';

function WireframeDiamond() {

  const pts = {
    top:    [160, 10],   
    left:   [10,  140],  
    right:  [310, 140],  
    mid:    [160, 190],  
    bottom: [160, 310],  
  };

  const lines = [
    [pts.top,   pts.left],
    [pts.top,   pts.right],
    [pts.top,   pts.mid],
    [pts.left,  pts.mid],
    [pts.right, pts.mid],
    [pts.left,  pts.bottom],
    [pts.right, pts.bottom],
    [pts.mid,   pts.bottom],
    [pts.left,  pts.right],
  ];

  return (
    <div className="diamond-wrapper">

      {/* SVG canvas */}
      <svg width="200" height="200" viewBox="0 0 320 320">

        {/* .map() */}
        {lines.map(([start, end], index) => (
          <line
            key={index}           
            x1={start[0]}         
            y1={start[1]}         
            x2={end[0]}           
            y2={end[1]}           
            stroke="#d4e600"      
            strokeWidth="1.2"
            opacity="0.75"
          />
        ))}

      </svg>
    </div>
  );
}

export default WireframeDiamond;
