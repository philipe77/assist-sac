export async function copyToClipboard(value: string): Promise<void> {
  if (!navigator.clipboard) {
    throw new Error("Clipboard API indisponível");
  }
  await navigator.clipboard.writeText(value);
}

