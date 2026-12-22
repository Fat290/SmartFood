import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StepText, stepParts } from "@/components/ui/StepText";

const LONG =
  "Sơ chế nguyên liệu: Xà lách, cà chua mua về rửa thật sạch, để ráo nước. Bông cải cắt thành các miếng nhỏ vừa ăn, rửa sạch và đem luộc chín, vớt ra để ráo. Trứng gà luộc chín và bóc sạch vỏ.";

describe("recipe steps", () => {
  it("splits a long 'Title: body' step into its title and one line per sentence", () => {
    expect(stepParts(LONG)).toEqual({
      title: "Sơ chế nguyên liệu",
      lines: [
        "Xà lách, cà chua mua về rửa thật sạch, để ráo nước.",
        "Bông cải cắt thành các miếng nhỏ vừa ăn, rửa sạch và đem luộc chín, vớt ra để ráo.",
        "Trứng gà luộc chín và bóc sạch vỏ.",
      ],
    });
  });

  it("leaves a short step as it is", () => {
    expect(stepParts("Boil the pasta. Drain it.")).toEqual({ title: null, lines: ["Boil the pasta. Drain it."] });
    expect(stepParts("Ướp thịt: muối, tiêu.")).toEqual({ title: "Ướp thịt", lines: ["muối, tiêu."] });
  });

  it("shows the title and the sentences as a list", () => {
    render(<StepText text={LONG} />);
    expect(screen.getByText("Sơ chế nguyên liệu")).toBeTruthy();
    expect(screen.getAllByRole("listitem")).toHaveLength(3);
  });
});
