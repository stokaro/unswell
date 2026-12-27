package repopolicy

import (
	"fmt"
	"io/fs"
	"slices"
	"strings"

	"go.yaml.in/yaml/v3"
)

type validationJob struct {
	Condition string `yaml:"if"`
	Optional  string `yaml:"continue-on-error"`
	Steps     []struct {
		Condition string `yaml:"if"`
		Optional  string `yaml:"continue-on-error"`
		Run       string `yaml:"run"`
	} `yaml:"steps"`
}

func (job validationJob) requires(command string) bool {
	if job.Condition != "" || job.Optional != "" {
		return false
	}
	for _, step := range job.Steps {
		if step.Condition == "" && step.Optional == "" && strings.TrimSpace(step.Run) == command {
			return true
		}
	}
	return false
}

func checkValidation(tree fs.FS, data []byte) error {
	var workflow struct {
		Jobs map[string]validationJob `yaml:"jobs"`
	}
	if err := yaml.Unmarshal(data, &workflow); err != nil {
		return fmt.Errorf("invalid CI workflow: %w", err)
	}
	for job, target := range map[string]string{"quality": "check", "race": "race", "fuzz": "fuzz"} {
		if !workflow.Jobs[job].requires("make " + target) {
			return fmt.Errorf("missing required CI step in %s: make %s", job, target)
		}
	}
	makefile, err := fs.ReadFile(tree, "Makefile")
	if err != nil {
		return err
	}
	return checkRecipes(string(makefile))
}

func checkRecipes(makefile string) error {
	for target, command := range map[string]string{
		"race":  "bash scripts/modules.sh test -race -timeout 60m",
		"fuzz":  "python3 -B scripts/validate_modules.py fuzz",
		"cover": "python3 -B scripts/validate_modules.py cover",
	} {
		if !strings.Contains("\n"+makefile+"\n", "\n"+target+":\n\t"+command+"\n") {
			return fmt.Errorf("missing validation recipe: %s", target)
		}
	}
	for line := range strings.SplitSeq(makefile, "\n") {
		line, _, _ = strings.Cut(line, "#")
		if deps, ok := strings.CutPrefix(line, "check:"); ok && slices.Contains(strings.Fields(deps), "cover") {
			return nil
		}
	}
	return fmt.Errorf("make check must collect coverage")
}
