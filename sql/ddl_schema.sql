-- Define the category of tools as an ENUM type for better data integrity and consistency. 
CREATE TYPE tool_category AS ENUM (
    'bi_visualization',
    'transformation',
    'python_data_libraries',
    'orchestration',
    'data_quality'
);

-- Dimension Table: Store information about open-source DA/DE tools on GitHub.
CREATE TABLE IF NOT EXISTS github_open_data_stack_tools (
    id BIGINT PRIMARY KEY,
    name TEXT NOT NULL,
    owner_login TEXT NOT NULL,
    category tool_category NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

-- Fact Table: Store metrics for open-source DA/DE tools on GitHub.
CREATE TABLE IF NOT EXISTS github_open_data_stack_tools_metrics (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    repo_id BIGINT REFERENCES github_open_data_stack_tools(id) NOT NULL,
    extracted_at TIMESTAMPTZ NOT NULL,
    pushed_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    stargazers_count INT NOT NULL,
    forks_count INT NOT NULL,
    subscribers_count INT NOT NULL,
    UNIQUE (repo_id, extracted_at)
);