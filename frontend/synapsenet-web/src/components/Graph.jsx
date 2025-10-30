import { useEffect, useMemo, useRef } from "react";
import * as d3 from "d3";

export default function Graph({ data, width = 900, height = 600 }) {
  const svgRef = useRef(null);
  const tooltipRef = useRef(null);

  const { nodes, links } = useMemo(() => {
    const nodes = [
      { id: data.meId, label: data.meName || "You", kind: "me", x: width / 2, y: height / 2 },
    ];
    const links = [];

    for (const m of data.matches) {
      nodes.push({ id: m.user_id, label: m.name, kind: "match" });

      if (m.supply_hits?.length) {
        links.push({ source: data.meId, target: m.user_id, type: "supply", topics: m.supply_hits });
      }
      if (m.demand_hits?.length) {
        links.push({ source: m.user_id, target: data.meId, type: "demand", topics: m.demand_hits });
      }
    }
    return { nodes, links };
  }, [data, width, height]);

  useEffect(() => {
    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const g = svg.append("g");

    const zoomBehavior = d3.zoom().on("zoom", (event) => {
      // TS wanted a string; in JS this also works, but to be explicit:
      g.attr("transform", event.transform.toString());
    });
    svg.call(zoomBehavior);

    const defs = svg.append("defs");
    defs.append("marker")
      .attr("id", "arrow-supply")
      .attr("viewBox", "0 -5 10 10")
      .attr("refX", 15).attr("refY", 0)
      .attr("markerWidth", 6).attr("markerHeight", 6)
      .attr("orient", "auto")
      .append("path").attr("d", "M0,-5L10,0L0,5").attr("fill", "#2ecc71");

    defs.append("marker")
      .attr("id", "arrow-demand")
      .attr("viewBox", "0 -5 10 10")
      .attr("refX", 15).attr("refY", 0)
      .attr("markerWidth", 6).attr("markerHeight", 6)
      .attr("orient", "auto")
      .append("path").attr("d", "M0,-5L10,0L0,5").attr("fill", "#3498db");

    const tooltip = d3.select(tooltipRef.current)
      .style("position", "fixed")
      .style("padding", "6px 8px")
      .style("background", "rgba(0,0,0,0.75)")
      .style("color", "#fff")
      .style("borderRadius", "6px")
      .style("pointerEvents", "none")
      .style("font", "12px sans-serif")
      .style("opacity", 0);

    const sim = d3.forceSimulation(nodes)
      .force("link", d3.forceLink(links).id(d => d.id).distance(140).strength(0.6))
      .force("charge", d3.forceManyBody().strength(-300))
      .force("center", d3.forceCenter(width / 2, height / 2));

    const linkSel = g.selectAll("line.link")
      .data(links)
      .enter()
      .append("line")
      .attr("class", "link")
      .attr("stroke", d => d.type === "supply" ? "#2ecc71" : "#3498db")
      .attr("stroke-width", 2)
      .attr("marker-end", d => d.type === "supply" ? "url(#arrow-supply)" : "url(#arrow-demand)")
      .on("mousemove", function (event, d) {
        tooltip.style("opacity", 1)
          .html(`<b>${d.type === "supply" ? "They can teach you" : "They want from you"}:</b><br>${d.topics.map(t => `<code>${t}</code>`).join(", ")}`)
          .style("left", event.clientX + 12 + "px")
          .style("top", event.clientY + 12 + "px");
        d3.select(this).attr("stroke-width", 3);
      })
      .on("mouseout", function () {
        tooltip.style("opacity", 0);
        d3.select(this).attr("stroke-width", 2);
      });

    const nodeSel = g.selectAll("circle.node")
      .data(nodes)
      .enter()
      .append("circle")
      .attr("class", "node")
      .attr("r", d => d.kind === "me" ? 16 : 10)
      .attr("fill", d => d.kind === "me" ? "#f39c12" : "#555")
      .attr("stroke", "#222")
      .attr("stroke-width", 1.5)
      .on("mousemove", function (event, d) {
        tooltip.style("opacity", 1)
          .html(`<b>${d.label || "You"}</b>`)
          .style("left", event.clientX + 12 + "px")
          .style("top", event.clientY + 12 + "px");
      })
      .on("mouseout", () => tooltip.style("opacity", 0))
      .call(
        d3.drag()
          .on("start", (event, d) => {
            if (!event.active) sim.alphaTarget(0.3).restart();
            d.fx = d.x ?? null;
            d.fy = d.y ?? null;
          })
          .on("drag", (event, d) => {
            d.fx = event.x;
            d.fy = event.y;
          })
          .on("end", (event, d) => {
            if (!event.active) sim.alphaTarget(0);
            d.fx = null;
            d.fy = null;
          })
      );

    const labelSel = g.selectAll("text.label")
      .data(nodes)
      .enter()
      .append("text")
      .attr("class", "label")
      .attr("font-size", d => d.kind === "me" ? 14 : 12)
      .attr("text-anchor", "middle")
      .attr("dy", d => d.kind === "me" ? -22 : -16)
      .text(d => (d.label?.length > 22 ? d.label.slice(0, 22) + "…" : d.label || ""));

    sim.on("tick", () => {
      linkSel
        .attr("x1", d => (typeof d.source === "string" ? 0 : d.source.x))
        .attr("y1", d => (typeof d.source === "string" ? 0 : d.source.y))
        .attr("x2", d => (typeof d.target === "string" ? 0 : d.target.x))
        .attr("y2", d => (typeof d.target === "string" ? 0 : d.target.y));

      nodeSel.attr("cx", d => d.x).attr("cy", d => d.y);
      labelSel.attr("x", d => d.x).attr("y", d => d.y);
    });

    return () => {
      sim.stop();
      svg.selectAll("*").remove();
    };
  }, [nodes, links, width, height]);

  return (
    <div style={{ width: "100%", overflow: "hidden" }}>
      <div style={{ display: "flex", gap: 16, marginBottom: 8, alignItems: "center", fontFamily: "Inter, system-ui, sans-serif" }}>
        <span style={{ fontWeight: 600 }}>Legend:</span>
        <span>
          <svg width="18" height="10"><line x1="0" y1="5" x2="18" y2="5" stroke="#2ecc71" strokeWidth="2"/></svg> Supply (they teach you)
        </span>
        <span>
          <svg width="18" height="10"><line x1="0" y1="5" x2="18" y2="5" stroke="#3498db" strokeWidth="2"/></svg> Demand (they want from you)
        </span>
        <span>
          <svg width="16" height="16"><circle cx="8" cy="8" r="7" fill="#f39c12" stroke="#222"/></svg> You
        </span>
      </div>

      <svg ref={svgRef} width={width} height={height} style={{ border: "1px solid #e5e7eb", background: "#fafafa" }} />
      <div ref={tooltipRef} />
    </div>
  );
}
