<?php

declare(strict_types=1);

namespace PrivacyEvidence\Run;

final class RunManifestWriter
{
    public function write(ResearchRun $run, string $path, RunStatus $status = RunStatus::Created): void
    {
        $path = $this->verifiedManifestPath($run, $path);
        $directory = dirname($path);
        if (!is_dir($directory) && !mkdir($directory, 0700, true) && !is_dir($directory)) {
            throw new \RuntimeException('Unable to create manifest directory.');
        }

        $json = json_encode(
            $run->toArray($status),
            JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR,
        ) . PHP_EOL;

        if (file_put_contents($path, $json, LOCK_EX) === false) {
            throw new \RuntimeException('Unable to write ResearchRun manifest.');
        }
    }

    /**
     * Only a local run's own manifest may be written. No arbitrary path or stream
     * wrapper is accepted, even when the run id originally came from CLI input.
     *
     * @psalm-taint-escape file
     */
    private function verifiedManifestPath(ResearchRun $run, string $path): string
    {
        if (
            preg_match('/^[a-zA-Z0-9_-]{1,80}$/D', $run->id) !== 1
            || str_contains($path, '://')
            || str_contains('/' . trim($path, '/') . '/', '/../')
            || basename($path) !== 'manifest.json'
            || basename(dirname($path)) !== $run->id
        ) {
            throw new \InvalidArgumentException('Invalid ResearchRun manifest path.');
        }

        return $path;
    }
}
