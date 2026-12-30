-- Bootstrap lazy.nvim
local lazypath = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
if not (vim.uv or vim.loop).fs_stat(lazypath) then
  local lazyrepo = "https://github.com/folke/lazy.nvim.git"
  local out = vim.fn.system({ "git", "clone", "--filter=blob:none", "--branch=stable", lazyrepo, lazypath })
  if vim.v.shell_error ~= 0 then
    vim.api.nvim_echo({
      { "Failed to clone lazy.nvim:\n", "ErrorMsg" },
      { out,                            "WarningMsg" },
      { "\nPress any key to exit..." },
    }, true, {})
    vim.fn.getchar()
    os.exit(1)
  end
end
vim.opt.rtp:prepend(lazypath)

vim.g.mapleader = " "

require("lazy").setup(
  "custom.lazy",
  {
    change_detection = {
      enabled = true,
      notify = false,
    },
  }
)

require("custom.mappings")
require("custom.general")
require("custom.utils")

vim.api.nvim_create_autocmd("User", {
  pattern = "TSUpdate",
  callback = function()
    ---@diagnostic disable-next-line: missing-fields
    require("nvim-treesitter.parsers").nftables = {
      install_info = {
        url = "https://github.com/acd407/tree-sitter-nftables",
        revision = "32afd3418f9380f8c84b2d7f4ab8e68431bde5ee",
        generate = true,
        generate_from_json = false,
        queries = "queries",
      },
    }
  end,
})
local langs = {
  "bash",
  "c",
  "cmake",
  "cpp",
  "java",
  "javascript",
  "json",
  "latex",
  "lua",
  "make",
  "markdown",
  "markdown_inline",
  "nftables",
  "ninja",
  "nix",
  "python",
  "rust",
  "sql",
  "toml",
  "vim",
  "yaml",
}
require("nvim-treesitter").install(langs)
vim.api.nvim_create_autocmd("FileType", {
  pattern = langs,
  callback = function() vim.treesitter.start() end,
})
