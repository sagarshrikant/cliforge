/* INFRASTRUCTURE test: checks that cmocka builds and runs. It has no trace
 * link; the trace checker skips UT-000. */
#include <setjmp.h>
#include <stdarg.h>
#include <stddef.h>
#include <stdint.h>

#include <cmocka.h>

static void test_UT_000_cmocka_smoke(void **state)
{
    (void)state;
    assert_int_equal(1 + 1, 2);
}

int main(void)
{
    const struct CMUnitTest tests[] = {
        cmocka_unit_test(test_UT_000_cmocka_smoke),
    };
    return cmocka_run_group_tests(tests, NULL, NULL);
}
