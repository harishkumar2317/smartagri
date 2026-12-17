import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import ConfidenceBar from "../components/ConfidenceBar";
import SeverityBadge from "../components/SeverityBadge";
import TopPredictions from "../components/TopPredictions";

describe("ConfidenceBar", () => {
  it("renders the percentage and exposes progressbar semantics", () => {
    render(<ConfidenceBar value={0.73} threshold={0.6} label="Confidence" />);
    expect(screen.getByText("73%")).toBeInTheDocument();
    const bar = screen.getByRole("progressbar", { name: "Confidence" });
    expect(bar).toHaveAttribute("aria-valuenow", "73");
    expect(bar).toHaveAttribute("aria-valuemin", "0");
    expect(bar).toHaveAttribute("aria-valuemax", "100");
  });

  it("clamps out-of-range values", () => {
    render(<ConfidenceBar value={1.4} />);
    expect(screen.getByRole("progressbar")).toHaveAttribute("aria-valuenow", "100");
  });
});

describe("SeverityBadge", () => {
  it("shows a custom label", () => {
    render(<SeverityBadge level="critical" label="Critical" />);
    expect(screen.getByText("Critical")).toBeInTheDocument();
  });
});

describe("TopPredictions", () => {
  it("lists predictions in order with a custom name renderer", () => {
    const items = [
      { class_id: "tomato_early_blight", crop: "Tomato", disease: "Early blight", confidence: 0.9 },
      { class_id: "tomato_healthy", crop: "Tomato", disease: "Healthy", confidence: 0.05 },
    ];
    render(<TopPredictions items={items} renderName={(item) => `Name: ${item.class_id}`} />);
    expect(screen.getByText("Name: tomato_early_blight")).toBeInTheDocument();
    expect(screen.getByText("Name: tomato_healthy")).toBeInTheDocument();
    expect(screen.getAllByRole("listitem")).toHaveLength(2);
  });
});
