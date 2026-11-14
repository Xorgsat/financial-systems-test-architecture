/**
 * Customer test data generator for creating isolated, unique test customers.
 */

export interface CustomerData {
  firstName: string;
  lastName: string;
  street: string;
  city: string;
  state: string;
  zipCode: string;
  phoneNumber: string;
  ssn: string;
  username: string;
  password: string;
}

export class CustomerFactory {
  /**
   * Create a unique CustomerData payload.
   * Note: ParaBank enforces a 20-character maximum on username (VARCHAR(20)).
   * Usernames exceeding 20 characters are truncated by the database, triggering collisions.
   */
  public static createUniqueCustomer(prefix: string = 'usr'): CustomerData {
    const timestampShort = Date.now().toString().slice(-6); // 6 digits
    const randomHex = Math.random().toString(36).substring(2, 6); // 4 chars
    // prefix (3) + _ + 6 + _ + 4 = 15 characters (safe within 20 char limit)
    const safePrefix = prefix.slice(0, 3);
    const uniqueId = `${safePrefix}_${timestampShort}_${randomHex}`;

    return {
      firstName: 'TestFirst',
      lastName: 'TestLast',
      street: '123 Quality Engineering Blvd',
      city: 'Testville',
      state: 'CA',
      zipCode: '90210',
      phoneNumber: '555-019-9821',
      ssn: `999-${Math.floor(10 + Math.random() * 89)}-${Math.floor(1000 + Math.random() * 8999)}`,
      username: uniqueId,
      password: 'SafePassword123!',
    };
  }
}
