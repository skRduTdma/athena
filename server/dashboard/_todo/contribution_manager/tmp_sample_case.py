from plot_saver import PlotSaver
from contribution_plotter import ContributionPlotter
from contribution_handler import ContributionHandler

scenario1 = [[10,0,0],[0,10,0],[0,0,10],[0,10,0],[0,0,10],[10,0,0]] # general case
scenario2 = [[10,0,0],[0,10,0],[10,0,0],[0,10,0],[10,0,0],[0,10,0]] # free rider
scenario3 = [[0,0,10],[0,0,10],[10,0,0],[0,0,10],[0,0,10],[0,0,10]] # over-contributor
scenarios = {
    "scenario1":   scenario1,
    "scenario2":   scenario2,
    "scenario3":   scenario3
}

plotting_methods = [
    'ternary',
    'horizontal'
]

if __name__ == '__main__':
    print('tmp_sample_case.py is being run directly')
    print('Running sample case...')
    plotsaver = PlotSaver(save_path='sample_plot/')
    
    for scenario_name in scenarios:
        scenario = scenarios[scenario_name]
        contribution_case = ContributionHandler(initial_state=scenario)
        contribution_plotter = ContributionPlotter()

        for plotting_method in plotting_methods:
            metrics = contribution_case.get_metrics()
            if plotting_method == 'ternary':
                for i in range(len(metrics)):
                    plt = contribution_plotter.plot(metrics[i], plotting_method)
                    plot_name = f"{scenario_name}_{plotting_method}_timestep_{i}.png"
                    plotsaver.save_plot(plt, plot_name)
            elif plotting_method == 'horizontal':
                plt = contribution_plotter.plot(scenario, plotting_method)
                plot_name = f"{scenario_name}_{plotting_method}.png"
                plotsaver.save_plot(plt, plot_name)
                '''
            if plotting_method == 'ternary':
                for i in range(len(metrics)):
                    plt = contribution_plotter.plot(metrics[i], plotting_method)
                    plot_name = scenario_name + "_plotting_method_" + plotting_method + "_timestep_" + str(i) + ".png"
                    plotsaver.save_plot(plt, plot_name)
            elif plotting_method == 'horizontal':
                plt = contribution_plotter.plot(metrics, plotting_method)
                plot_name = scenario_name + "_plotting_method_" + plotting_method + ".png"
                plotsaver.save_plot(plt, plot_name)
                '''