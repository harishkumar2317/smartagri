import { useCallback, useEffect, useRef, useState } from "react";

/**
 * Run an async function and track loading / error / data state.
 * The latest run wins; stale responses are ignored.
 *
 * @param {() => Promise<unknown>} asyncFn function to run
 * @param {Array} deps dependency list (like useEffect)
 */
export function useAsync(asyncFn, deps = []) {
  const [state, setState] = useState({ loading: true, error: null, data: null });
  const runId = useRef(0);
  const fnRef = useRef(asyncFn);
  fnRef.current = asyncFn;

  const run = useCallback(() => {
    const id = ++runId.current;
    setState((prev) => ({ ...prev, loading: true, error: null }));
    fnRef
      .current()
      .then((data) => {
        if (id === runId.current) setState({ loading: false, error: null, data });
      })
      .catch((err) => {
        if (id === runId.current) setState({ loading: false, error: err.message || String(err), data: null });
      });
  }, []);

  useEffect(() => {
    run();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  return { ...state, reload: run };
}
