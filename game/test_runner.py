from django.test.runner import DiscoverRunner
class GameTestRunner(DiscoverRunner):
    """Keep legacy experimental scripts out of the default Django test discovery."""
    def run_tests(self,test_labels,**kwargs):
        return super().run_tests(test_labels or ['game','engine'],**kwargs)
