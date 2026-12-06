find_package(cmocka CONFIG REQUIRED)

# Test code is C99 (cmocka needs it); the tool code stays C11.
add_executable(test_cmocka_smoke unit/test_cmocka_smoke.c)
target_link_libraries(test_cmocka_smoke PRIVATE cmocka::cmocka)
set_target_properties(test_cmocka_smoke PROPERTIES
    C_STANDARD 99
    C_STANDARD_REQUIRED ON
    C_EXTENSIONS OFF)
add_test(NAME test_UT_000_cmocka_smoke COMMAND test_cmocka_smoke)

# Fixture tests of scripts/check_trace.py. Infrastructure, so UT-000 and no trace link.
set(trace_dir ${CMAKE_CURRENT_SOURCE_DIR}/trace)
function(add_trace_case name want_exit pattern)
    add_test(NAME test_UT_000_check_trace_${name}
             COMMAND sh ${trace_dir}/run_case.sh ${trace_dir}/fixtures/${name} ${want_exit} ${pattern})
endfunction()
add_trace_case(good 0 passed)
add_trace_case(unknown_id 1 UT-002)
add_trace_case(missing_test 1 UT-003)
add_trace_case(malformed 1 malformed)
add_trace_case(duplicate 1 duplicate)
