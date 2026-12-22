/** A recipe step "Title: body" (how Bách hoá Xanh writes them) as its title and the body, a long body one line per
 * sentence (user decision 2026-12-22); a short step stays as it is. */
export function stepParts(text: string): { title: string | null; lines: string[] } {
  const m = /^([^:.!?\n]{3,60}):\s+(\S[\s\S]*)$/.exec(text.trim());
  const [title, body] = m ? [m[1], m[2]] : [null, text.trim()];
  return { title, lines: body.length > 140 ? body.split(/(?<=[.!?])\s+/).filter(Boolean) : [body] };
}

export function StepText({ text }: { text: string }) {
  const { title, lines } = stepParts(text);
  return (
    <div className="flex min-w-0 flex-col gap-1">
      {title ? <span className="font-medium text-ink">{title}</span> : null}
      {lines.length > 1 ? (
        <ul className="flex list-disc flex-col gap-1 pl-4 marker:text-body">
          {lines.map((l, i) => (
            <li key={i}>{l}</li>
          ))}
        </ul>
      ) : (
        <span>{lines[0]}</span>
      )}
    </div>
  );
}
