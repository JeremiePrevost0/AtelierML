cmake_minimum_required(VERSION 3.21)
project(bibliotheque LANGUAGES CXX)

set(CORE_SOURCES
    book.cpp
    library.cpp
    user.cpp
    filemanager.cpp
)

add_library(bibliotheque_core STATIC ${CORE_SOURCES})

add_executable(${PROJECT_NAME} main.cpp)
target_link_libraries(${PROJECT_NAME} PRIVATE bibliotheque_core)

set(BIBLIOTHEQUE_COMPILE_OPTIONS -Wall -Wextra -Wpedantic)

set_target_properties(bibliotheque_core PROPERTIES
    CXX_STANDARD 17
    CXX_STANDARD_REQUIRED YES
    CXX_EXTENSIONS NO
    POSITION_INDEPENDENT_CODE ON
)
target_compile_options(bibliotheque_core PRIVATE ${BIBLIOTHEQUE_COMPILE_OPTIONS})

set_target_properties(${PROJECT_NAME} PROPERTIES
    CXX_STANDARD 17
    CXX_STANDARD_REQUIRED YES
    CXX_EXTENSIONS NO
)
target_compile_options(${PROJECT_NAME} PRIVATE ${BIBLIOTHEQUE_COMPILE_OPTIONS})

option(BUILD_PYTHON_BINDINGS "Construire les bindings Python (pybind11)" ON)
if(BUILD_PYTHON_BINDINGS)
    if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/python_bindings.cpp")
        find_package(pybind11 CONFIG REQUIRED)
        pybind11_add_module(bibliotheque_py python_bindings.cpp)
        target_link_libraries(bibliotheque_py PRIVATE bibliotheque_core)
        set_target_properties(bibliotheque_py PROPERTIES
            CXX_STANDARD 17
            CXX_STANDARD_REQUIRED YES
            CXX_EXTENSIONS NO
        )
        target_compile_options(bibliotheque_py PRIVATE ${BIBLIOTHEQUE_COMPILE_OPTIONS})
    else()
        message(STATUS "python_bindings.cpp absent - module Python non construit (etape 2)")
    endif()
endif()
