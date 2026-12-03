const styles = {
  success: "border-emerald-200 bg-emerald-50 text-emerald-950",
  warning: "border-amber-200 bg-amber-50 text-amber-950",
  danger: "border-rose-200 bg-rose-50 text-rose-950",
  info: "border-slate-200 bg-slate-50 text-slate-800"
};

const icons = {
  success: "✓",
  warning: "!",
  danger: "!",
  info: "i"
};

export default function AlertCard({ title, children, tone = "info" }) {
  const isError = tone === "danger";

  return (
    <section
      className={`rounded-2xl border p-4 sm:p-5 ${styles[tone] || styles.info}`}
      role={isError ? "alert" : "status"}
    >
      <div className="flex items-start gap-3">
        <span
          aria-hidden="true"
          className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-white/80 text-sm font-bold"
        >
          {icons[tone] || icons.info}
        </span>
        <div className="min-w-0 flex-1">
          {title && <h3 className="mb-1 font-bold">{title}</h3>}
          <div className="text-sm leading-6">{children}</div>
        </div>
      </div>
    </section>
  );
}
