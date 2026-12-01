import unittest
from hub.services.kernel_limits import NOTEBOOK_THREAD_LIMITS, limit_notebook_threads


class NotebookKernelLimitsTests(unittest.TestCase):
    def test_scientific_threadpools_are_bounded_without_mutating_caller(self):
        original = {'CUSTOM_NOTE': 'keep', 'OPENBLAS_NUM_THREADS': '32'}
        result = limit_notebook_threads(original)
        self.assertEqual(original['OPENBLAS_NUM_THREADS'], '32')
        self.assertEqual(result['CUSTOM_NOTE'], 'keep')
        self.assertEqual(set(NOTEBOOK_THREAD_LIMITS),
                         {'OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS',
                          'NUMEXPR_NUM_THREADS','NUMEXPR_MAX_THREADS',
                          'VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS','NUMBA_NUM_THREADS'})
        self.assertTrue(all(result[name] == '1' for name in NOTEBOOK_THREAD_LIMITS))

if __name__ == '__main__':
    unittest.main()
