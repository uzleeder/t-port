/** Code-rendered credit; vector paths and brand proportions follow uzleeder.uz. */
export function UzLeederCard() {
  return (
    <a
      href="https://uzleeder.uz/"
      aria-label="Engineered by UzLeeder — visit uzleeder.uz"
      className="uzleeder-card inline-flex max-w-full flex-col gap-2 rounded-[14px] border px-3.5 py-2.5 transition-shadow focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-blue"
    >
      <h2 className="text-[8px] font-semibold leading-none tracking-[0.22em] text-[var(--uz-card-muted)]">
        ENGINEERED BY
      </h2>
      <div className="flex items-center gap-2.5">
        <svg viewBox="0 0 48 44" width="30" height="28" className="shrink-0 overflow-visible" fill="none" aria-hidden="true">
          <path d="M4 41 24 5l20 36" stroke="var(--uz-card-red)" strokeWidth="7" strokeMiterlimit="10" />
          <path d="M14 41 24 23l10 18" stroke="var(--uz-card-ink)" strokeWidth="5.5" strokeMiterlimit="10" />
        </svg>
        <div>
          <p className="text-[20.5px] font-extrabold leading-none tracking-[-0.02em]">
            <span className="text-[var(--uz-card-ink)]">Uz</span><span className="text-[var(--uz-card-red)]">Leeder</span>
          </p>
          <p className="mt-1 pl-px text-[8px] font-bold uppercase leading-none tracking-[0.42em] text-[var(--uz-card-muted)]">
            For Leaders
          </p>
        </div>
      </div>
    </a>
  );
}
