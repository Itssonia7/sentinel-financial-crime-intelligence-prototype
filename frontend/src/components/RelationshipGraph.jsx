import { useEffect, useRef } from "react";
import cytoscape from "cytoscape";

export default function RelationshipGraph({ graph }) {
  const containerRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current || !graph?.nodes?.length) {
      return;
    }

    const cy = cytoscape({
      container: containerRef.current,

      elements: [
        ...graph.nodes,
        ...graph.edges
      ],

      layout: {
        name: "cose",
        animate: false,
        nodeRepulsion: 6500,
        idealEdgeLength: 85,
        gravity: 0.25,
        padding: 35
      },

      style: [
        {
          selector: "node",
          style: {
            label: "data(label)",
            color: "#e5e7eb",
            "font-size": 10,
            "font-weight": 600,
            "text-valign": "center",
            "text-halign": "center",
            "text-wrap": "wrap",
            "text-max-width": 85,
            width: 48,
            height: 48,
            "border-width": 2
          }
        },

        {
          selector: 'node[type = "customer"]',
          style: {
            "background-color": "#164e8a",
            "border-color": "#38bdf8",
            shape: "ellipse"
          }
        },

        {
          selector: 'node[type = "merchant"]',
          style: {
            "background-color": "#713f12",
            "border-color": "#fbbf24",
            shape: "round-rectangle"
          }
        },

        {
          selector: "edge",
          style: {
            width: 1.2,
            "line-color": "#475569",
            "target-arrow-color": "#64748b",
            "target-arrow-shape": "triangle",
            "curve-style": "bezier",
            "arrow-scale": 0.7,
            opacity: 0.65
          }
        },

        {
          selector: ":selected",
          style: {
            "border-width": 4,
            "border-color": "#ffffff"
          }
        }
      ],

      minZoom: 0.3,
      maxZoom: 3,
      wheelSensitivity: 0.2
    });

    return () => {
      cy.destroy();
    };
  }, [graph]);

  if (!graph?.nodes?.length) {
    return (
      <div className="graph-empty">
        No relationship records available.
      </div>
    );
  }

  return (
    <div className="graph-container">
      <div
        className="graph-canvas"
        ref={containerRef}
      />

      <div className="graph-legend">
        <span>
          <i className="legend-dot customer-dot" />
          Customer
        </span>

        <span>
          <i className="legend-dot merchant-dot" />
          Merchant
        </span>

        <span>→ Transaction direction</span>
      </div>
    </div>
  );
}