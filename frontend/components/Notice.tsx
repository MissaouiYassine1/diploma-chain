type Props = {
  kind: "error" | "success" | "info";
  children: React.ReactNode;
};

const styles = {
  error: "border-red-300 bg-red-50 text-red-800 dark:border-red-900 dark:bg-red-950 dark:text-red-200",
  success: "border-green-300 bg-green-50 text-green-800 dark:border-green-900 dark:bg-green-950 dark:text-green-200",
  info: "border-blue-300 bg-blue-50 text-blue-800 dark:border-blue-900 dark:bg-blue-950 dark:text-blue-200",
};

/** Bandeau de message (remplace alert()). */
export default function Notice({ kind, children }: Props) {
  return (
    <div role={kind === "error" ? "alert" : "status"} className={`rounded-lg border p-3 text-sm ${styles[kind]}`}>
      {children}
    </div>
  );
}
