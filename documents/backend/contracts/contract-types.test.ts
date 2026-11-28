import type {
  Id, Money, VoiceDraft, TransactionInput, TransactionUpdateInput,
  GoalEntryInput, GoalUpdateInput, paths, operations,
} from "./mobile-contracts";

// Type-level checks supplement runtime schema probes; TS cannot validate regex,
// amount ranges, byte limits or stateful ownership/balance invariants.
type Assert<T extends true> = T;
type Equal<A, B> = (<T>() => T extends A ? 1 : 2) extends
  (<T>() => T extends B ? 1 : 2) ? true : false;
type _IdsAreStrings = Assert<Equal<Id, string>>;
type _MoneyIsString = Assert<Equal<Money, string>>;
type _UnknownNotReady = Assert<Equal<
  Extract<VoiceDraft, { actionType: "UNKNOWN" }>["status"],
  "NEEDS_INPUT" | "UNSUPPORTED"
>>;
type _NoteRequiredOnPatch = Assert<Equal<
  Pick<TransactionUpdateInput, "note">, { note: string | null }
>>;
type _NoSourceOnPatch = Assert<Equal<Extract<keyof TransactionUpdateInput, "source">, never>>;
type _NoWalletOnEntry = Assert<Equal<Extract<keyof GoalEntryInput, "walletId">, never>>;
type _NoWalletOnGoalUpdate = Assert<Equal<Extract<keyof GoalUpdateInput, "walletId">, never>>;
type _CreateBody = Assert<Equal<
  operations["createTransaction"]["requestBody"]["content"]["application/json"],
  TransactionInput
>>;
type _DeleteNoBody = Assert<Equal<paths["/api/v1/transactions/{id}"]["delete"]["requestBody"], undefined>>;
type _RestoreBody = Assert<Equal<
  operations["restoreGoal"]["requestBody"]["content"]["application/json"], { version: number }
>>;

const expenseWithoutNote: TransactionInput = {
  walletId: "1", type: "EXPENSE", amount: "50000", categoryCode: "FOOD",
  occurredOn: "2026-11-15", source: "MANUAL",
};
const entry: GoalEntryInput = { type: "ALLOCATE", amount: "100000", note: null };
void expenseWithoutNote;
void entry;
// @ts-expect-error IDs are strings, never numbers.
const badId: Id = 1;
// @ts-expect-error Money is a decimal string.
const badMoney: Money = 50000;
void badId;
void badMoney;
