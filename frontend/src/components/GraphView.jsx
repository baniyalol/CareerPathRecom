import { useRef, useCallback, useEffect, useMemo, useState } from 'react';
import ForceGraph2D from 'react-force-graph-2d';
import { HiOutlineZoomIn, HiOutlineZoomOut, HiOutlineRefresh } from 'react-icons/hi';

// Department colors - emerald/teal theme
const DEPARTMENT_COLORS = {
  'Engineering': '#10b981',  // Primary emerald
  'Data': '#14b8a6',         // Teal
  'Product': '#f59e0b',      // Amber accent
  'Design': '#8b5cf6',       // Purple for creative
};

const DEFAULT_COLOR = '#6366f1';

function GraphView({ data, highlightedPath = [], onNodeClick, selectedNode }) {
  const fgRef = useRef();
  const containerRef = useRef();
  const [dimensions, setDimensions] = useState({ width: 800, height: 500 });
  const [hoveredNode, setHoveredNode] = useState(null);

  // Update dimensions on resize
  useEffect(() => {
    const updateDimensions = () => {
      if (containerRef.current) {
        const rect = containerRef.current.getBoundingClientRect();
        setDimensions({
          width: rect.width,
          height: rect.height - 50, // Account for controls
        });
      }
    };

    updateDimensions();
    window.addEventListener('resize', updateDimensions);
    return () => window.removeEventListener('resize', updateDimensions);
  }, []);

  // Process graph data
  const graphData = useMemo(() => {
    if (!data?.nodes || !data?.links) return { nodes: [], links: [] };

    const highlightSet = new Set(highlightedPath);
    
    // Create nodes with visual properties
    const nodes = data.nodes.map(node => ({
      ...node,
      isHighlighted: highlightSet.has(node.id),
      color: DEPARTMENT_COLORS[node.department] || DEFAULT_COLOR,
    }));

    // Create links with visual properties
    const links = data.links.map(link => {
      const sourceHighlighted = highlightSet.has(link.source);
      const targetHighlighted = highlightSet.has(link.target);
      
      // Check if this link is part of the consecutive path
      const sourceIdx = highlightedPath.indexOf(link.source);
      const targetIdx = highlightedPath.indexOf(link.target);
      const isConsecutive = sourceIdx !== -1 && targetIdx !== -1 && 
                           (targetIdx === sourceIdx + 1 || sourceIdx === targetIdx + 1);

      return {
        ...link,
        isHighlighted: isConsecutive,
      };
    });

    return { nodes, links };
  }, [data, highlightedPath]);

  // Node canvas rendering
  const nodeCanvasObject = useCallback((node, ctx, globalScale) => {
    const label = node.title;
    const fontSize = 12 / globalScale;
    const nodeSize = node.isHighlighted ? 10 : 6;
    const isHovered = hoveredNode === node.id;
    const isSelected = selectedNode?.id === node.id;

    // Draw node circle
    ctx.beginPath();
    ctx.arc(node.x, node.y, nodeSize, 0, 2 * Math.PI, false);
    
    // Set fill color based on state
    if (node.isHighlighted) {
      ctx.fillStyle = node.color;
      ctx.shadowColor = node.color;
      ctx.shadowBlur = 15;
    } else if (isHovered || isSelected) {
      ctx.fillStyle = node.color;
      ctx.shadowColor = node.color;
      ctx.shadowBlur = 10;
    } else {
      ctx.fillStyle = `${node.color}80`; // 50% opacity
      ctx.shadowBlur = 0;
    }
    
    ctx.fill();
    ctx.shadowBlur = 0;

    // Draw border for highlighted nodes
    if (node.isHighlighted || isSelected) {
      ctx.strokeStyle = '#fff';
      ctx.lineWidth = 2 / globalScale;
      ctx.stroke();
    }

    // Draw label
    if (globalScale > 0.5 || node.isHighlighted || isHovered) {
      ctx.font = `${node.isHighlighted ? 'bold ' : ''}${fontSize}px DM Sans, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      
      // Label background
      const textWidth = ctx.measureText(label).width;
      const bgPadding = 4 / globalScale;
      ctx.fillStyle = 'rgba(12, 18, 34, 0.9)';
      ctx.fillRect(
        node.x - textWidth / 2 - bgPadding,
        node.y + nodeSize + 2,
        textWidth + bgPadding * 2,
        fontSize + bgPadding
      );

      // Label text
      ctx.fillStyle = node.isHighlighted ? '#fff' : '#94a3b8';
      ctx.fillText(label, node.x, node.y + nodeSize + 4);
    }
  }, [hoveredNode, selectedNode]);

  // Link canvas rendering
  const linkCanvasObject = useCallback((link, ctx, globalScale) => {
    const start = link.source;
    const end = link.target;

    if (!start.x || !end.x) return;

    ctx.beginPath();
    ctx.moveTo(start.x, start.y);
    ctx.lineTo(end.x, end.y);

    if (link.isHighlighted) {
      // Highlighted path link - emerald color
      ctx.strokeStyle = '#10b981';
      ctx.lineWidth = 3 / globalScale;
      ctx.shadowColor = '#10b981';
      ctx.shadowBlur = 10;
    } else {
      // Normal link
      ctx.strokeStyle = 'rgba(71, 85, 105, 0.3)';
      ctx.lineWidth = 1 / globalScale;
      ctx.shadowBlur = 0;
    }

    ctx.stroke();
    ctx.shadowBlur = 0;

    // Draw arrow for direction
    const arrowLength = 8 / globalScale;
    const angle = Math.atan2(end.y - start.y, end.x - start.x);
    const midX = (start.x + end.x) / 2;
    const midY = (start.y + end.y) / 2;

    ctx.beginPath();
    ctx.moveTo(midX, midY);
    ctx.lineTo(
      midX - arrowLength * Math.cos(angle - Math.PI / 6),
      midY - arrowLength * Math.sin(angle - Math.PI / 6)
    );
    ctx.lineTo(
      midX - arrowLength * Math.cos(angle + Math.PI / 6),
      midY - arrowLength * Math.sin(angle + Math.PI / 6)
    );
    ctx.closePath();
    ctx.fillStyle = link.isHighlighted ? '#10b981' : 'rgba(71, 85, 105, 0.5)';
    ctx.fill();
  }, []);

  // Handlers
  const handleNodeHover = useCallback((node) => {
    setHoveredNode(node?.id || null);
    document.body.style.cursor = node ? 'pointer' : 'default';
  }, []);

  const handleNodeClick = useCallback((node) => {
    if (onNodeClick) {
      onNodeClick(node);
    }
  }, [onNodeClick]);

  const handleZoomIn = () => {
    fgRef.current?.zoom(1.5, 400);
  };

  const handleZoomOut = () => {
    fgRef.current?.zoom(0.67, 400);
  };

  const handleReset = () => {
    fgRef.current?.zoomToFit(400, 50);
  };

  // Center on highlighted path when it changes
  useEffect(() => {
    if (highlightedPath.length > 0 && fgRef.current) {
      setTimeout(() => {
        fgRef.current.zoomToFit(400, 100);
      }, 500);
    }
  }, [highlightedPath]);

  return (
    <div ref={containerRef} className="relative w-full h-full">
      {/* Controls */}
      <div className="absolute top-0 right-0 z-10 flex gap-2">
        <button
          onClick={handleZoomIn}
          className="p-2 bg-surface-overlay hover:bg-dark-700 border border-dark-600 rounded-lg transition-colors"
          title="Zoom In"
        >
          <HiOutlineZoomIn className="w-4 h-4 text-dark-300" />
        </button>
        <button
          onClick={handleZoomOut}
          className="p-2 bg-surface-overlay hover:bg-dark-700 border border-dark-600 rounded-lg transition-colors"
          title="Zoom Out"
        >
          <HiOutlineZoomOut className="w-4 h-4 text-dark-300" />
        </button>
        <button
          onClick={handleReset}
          className="p-2 bg-surface-overlay hover:bg-dark-700 border border-dark-600 rounded-lg transition-colors"
          title="Reset View"
        >
          <HiOutlineRefresh className="w-4 h-4 text-dark-300" />
        </button>
      </div>

      {/* Legend */}
      <div className="absolute bottom-0 left-0 z-10 flex flex-wrap gap-3 p-2 bg-surface/90 rounded-lg backdrop-blur-sm border border-dark-700/50">
        {Object.entries(DEPARTMENT_COLORS).map(([dept, color]) => (
          <div key={dept} className="flex items-center gap-1.5">
            <div 
              className="w-3 h-3 rounded-full" 
              style={{ backgroundColor: color }}
            />
            <span className="text-xs text-dark-400">{dept}</span>
          </div>
        ))}
      </div>

      {/* Node info tooltip */}
      {hoveredNode && graphData.nodes.find(n => n.id === hoveredNode) && (
        <div className="tooltip top-12 left-4">
          {(() => {
            const node = graphData.nodes.find(n => n.id === hoveredNode);
            return (
              <>
                <div className="font-semibold text-dark-100">{node.title}</div>
                <div className="text-dark-400 text-xs mt-1">
                  {node.department} • Level {node.level}
                </div>
                {node.avg_salary > 0 && (
                  <div className="text-accent-400 text-xs mt-1">
                    ${node.avg_salary.toLocaleString()}/year
                  </div>
                )}
              </>
            );
          })()}
        </div>
      )}

      {/* Graph */}
      <ForceGraph2D
        ref={fgRef}
        graphData={graphData}
        width={dimensions.width}
        height={dimensions.height}
        nodeCanvasObject={nodeCanvasObject}
        linkCanvasObject={linkCanvasObject}
        onNodeHover={handleNodeHover}
        onNodeClick={handleNodeClick}
        nodeRelSize={6}
        linkDirectionalArrowLength={0}
        linkDirectionalArrowRelPos={0.5}
        cooldownTicks={100}
        d3AlphaDecay={0.02}
        d3VelocityDecay={0.3}
        enableNodeDrag={true}
        enableZoomInteraction={true}
        enablePanInteraction={true}
        backgroundColor="transparent"
      />
    </div>
  );
}

export default GraphView;
