import { describe, expect, it } from 'vitest';
import { adjustDraft } from './QuickLog';

describe('quick draft adjustments', () => {
  it('adds without auto-saving or modifying invalid inputs', () => {
    expect(adjustDraft('', 500, 'steps')).toBe('500');
    expect(adjustDraft('1200', 500, 'steps')).toBe('1700');
    expect(adjustDraft('12a', 500, 'steps')).toBeNull();
    expect(adjustDraft('1.5', 500, 'steps')).toBeNull();
    expect(adjustDraft('1,45', 0.25, 'water')).toBe('1.7');
  });
  it('stays within the entry bounds', () => {
    expect(adjustDraft('100', -500, 'steps')).toBe('0');
    expect(adjustDraft('199999', 1000, 'steps')).toBe('200000');
    expect(adjustDraft('0.1', -0.25, 'water')).toBe('0');
    expect(adjustDraft('19.9', 0.5, 'water')).toBe('20');
  });
});