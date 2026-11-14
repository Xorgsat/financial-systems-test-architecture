/**
 * Monetary utilities enforcing integer minor-unit (cents) arithmetic
 * to eliminate binary floating-point representation drift.
 */

export class Money {
  /**
   * Convert a decimal dollar amount string or number to integer cents.
   * Example: "25.50" -> 2550
   */
  public static toCents(dollars: string | number): number {
    if (typeof dollars === 'string') {
      // Strip currency signs, whitespace, and commas
      const clean = dollars.replace(/[$,\s]/g, '');
      const parsed = parseFloat(clean);
      if (isNaN(parsed)) {
        throw new Error(`Invalid monetary amount string: "${dollars}"`);
      }
      return Math.round(parsed * 100);
    }
    return Math.round(dollars * 100);
  }

  /**
   * Convert integer cents to standard USD format.
   * Example: 2550 -> "$25.50", -1500 -> "-$15.00"
   */
  public static fromCents(cents: number): string {
    const isNegative = cents < 0;
    const absCents = Math.abs(cents);
    const dollars = Math.floor(absCents / 100);
    const remainder = absCents % 100;
    const formatted = `${dollars}.${remainder.toString().padStart(2, '0')}`;
    return isNegative ? `-$${formatted}` : `$${formatted}`;
  }

  /**
   * Parse a UI-formatted currency string into cents.
   * Handles negative amounts like "-$2,375.00" or "($2,375.00)" or "$100.00".
   */
  public static parseUiAmount(uiText: string): number {
    const trimmed = uiText.trim();
    const isNegative = trimmed.startsWith('-') || (trimmed.startsWith('(') && trimmed.endsWith(')'));
    const numericStr = trimmed.replace(/[^0-9.]/g, '');
    const cents = Money.toCents(numericStr);
    return isNegative ? -cents : cents;
  }
}
