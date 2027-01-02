import { render } from '@testing-library/react';
import { DurationInstrument, FieldDial } from './FieldInstruments';

describe('field instruments', () => {
  it('preserves missing, zero and factual recorded percentages without inventing a reading', () => {
    const { container, rerender } = render(<FieldDial kind="water" tracked={false} percentage={83}/>);
    expect(container.querySelector('.field-instrument__arc')).toBeNull();
    expect(container.querySelector('.field-instrument__surface')).toBeNull();
    rerender(<FieldDial kind="water" tracked percentage={0}/>);
    expect(container.querySelector('.field-instrument__arc')).toBeNull();
    rerender(<FieldDial kind="water" tracked percentage={41}/>);
    expect(container.querySelector('.field-instrument__arc')).toHaveAttribute('stroke-dasharray', '41 100');
    expect(container.querySelector('.field-instrument__surface')).toBeInTheDocument();
    rerender(<FieldDial kind="water" tracked percentage={115}/>);
    expect(container.querySelector('.field-instrument__arc')).toHaveAttribute('stroke-dasharray', '100 100');
    rerender(<FieldDial kind="steps" tracked percentage={-2}/>);
    expect(container.querySelector('.field-instrument__arc')).toBeNull();
    expect(container.querySelector('.field-instrument--recorded')).toBeNull();
  });

  it('assigns distinct SVG fragment ids when rendered together', () => {
    const { container } = render(<><FieldDial kind="steps" tracked percentage={50}/><FieldDial kind="water" tracked percentage={50}/><DurationInstrument value="20" language="en"/></>);
    const ids = Array.from(container.querySelectorAll('[id]'), el=>el.id);
    expect(new Set(ids).size).toBe(ids.length);
    for (const el of container.querySelectorAll('svg')) expect(el.closest('[aria-hidden=true]')).not.toBeNull();
  });

  it('previews only a valid duration without introducing a running clock or saving', () => {
    const { container, rerender } = render(<DurationInstrument value="" language="he"/>);
    const readout=()=>container.querySelector('.duration-instrument__readout strong');
    expect(readout()).toHaveTextContent('—');
    for (const input of ['0', '-1', '601', '1e2', '3.5', 'abc']) {
      rerender(<DurationInstrument value={input} language="he"/>);
      expect(readout()).toHaveTextContent('—');
      expect(container.querySelector('.duration-instrument__arc')).toBeNull();
    }
    rerender(<DurationInstrument value="30" language="he"/>);
    expect(readout()).toHaveTextContent('30');
    expect(container.querySelector('.duration-instrument__arc')).toHaveAttribute('stroke-dasharray','30 600');
    rerender(<DurationInstrument value="600" language="es"/>);
    expect(readout()).toHaveTextContent('600');
    expect(container.querySelector('.duration-instrument__arc')).toHaveAttribute('stroke-dasharray','600 600');
  });
});
